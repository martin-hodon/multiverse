# bigD_lib.py (2026-11-21, tools/creaturegen/rework/bigmam/): helpers for the sea mammals of the kin rework -- the
# PORPOISE, BELUGA, SPERM WHALE and MANATEE. Each species is its own script on these: a "parts" rig of the dolphin's
# kind (body -> head, the flippers, four tail bones pitching: the flukes beat up and down), the trunk as round tubes
# through stations (x, top, bottom, half width), the fins as faired `fin` sheets (sc/sea3/gen/cetlib.py, imported, not
# changed), countershading by `sculpt.shade`, and the file written whole (cetlib.write_to). Rest frame: x forward, y up,
# z LEFT, metres; the body's axis about y = 0.
import sys, os, math
sys.path.insert(0, "/home/martin/store/apps/multiverse/tools/creaturegen/sc/sea3/gen")
from cetlib import *          # noqa: F401,F403  (S, Rig, trunk_tubes, dorsal_sheet, flipper_sheet, fluke_sheet2, smooth, ...)

OUT = "/tmp/claude-1000/-home-martin-store-apps-multiverse/f1a44e89-f94a-4575-b194-571b4be2af73/scratchpad/rework/bigmam"
HERE = os.path.dirname(os.path.abspath(__file__))

def cet_rig(head_x, pect, XT, hz, body_r, head_r, neck=None, head_deg=0.0, pect_deg=5.0, degs=(3.5, 7.0, 10.0, 16.0), color="@skin"):
    """the swimmer's rig: body (root) -> [neck ->] head; pectL/R at `pect` (x, y, |z|); tail1..3, fluke at XT (x
    descending) each a beat behind. neck: an x for a NECK bone (the beluga's flexible neck: it turns the head side to
    side, axis y, head_deg). Returns (R, bone_x)"""
    R = Rig()
    R.add("body", None, [0, 0, 0], shape=tube_part([head_x, 0, 0], [XT[0], 0, 0], body_r, body_r * 0.9), color=color,
          anim={"axis": "z", "deg": 0.8, "speed": hz, "phase": 2.6})
    if neck is not None:
        R.add("neck", "body", [neck, 0, 0], shape={"shape": "sphere", "size": {"r": head_r}}, color=color,
              anim={"axis": "y", "deg": head_deg * 0.5, "speed": hz * 0.35, "phase": 1.0})
        R.add("head", "neck", [head_x - neck, 0, 0], shape={"shape": "sphere", "size": {"r": head_r}}, color=color,
              anim={"axis": "y", "deg": head_deg, "speed": hz * 0.35, "phase": 1.4})
    else:
        R.add("head", "body", [head_x, 0, 0], shape={"shape": "sphere", "size": {"r": head_r}}, color=color,
              anim={"axis": "y", "deg": head_deg, "speed": hz * 0.5, "phase": 1.0} if head_deg else None)
    for side, s in (("L", 1), ("R", -1)):
        R.add(f"pect{side}", "body", [pect[0], pect[1], s * pect[2]], shape={"shape": "sphere", "size": {"r": body_r * 0.15}}, color=color,
              anim={"axis": "x", "deg": s * pect_deg, "speed": hz * 0.5, "phase": 0.4})
    ph = [0.0, -0.55, -1.1, -1.75]
    par, x0 = "body", 0.0
    for j, x in enumerate(XT):
        nm = f"tail{j + 1}" if j < 3 else "fluke"
        R.add(nm, par, [x - x0, 0.0, 0], shape={"shape": "sphere", "size": {"r": body_r * (0.5 - 0.1 * j)}}, color=color,
              anim={"axis": "z", "deg": degs[j], "speed": hz, "phase": ph[j]})
        par, x0 = nm, x
    def bone_x(x):
        if x > head_x: return "head"
        if neck is not None and x > neck: return "neck"
        if x > XT[0]: return "body"
        if x > XT[1]: return "tail1"
        if x > XT[2]: return "tail2"
        if x > XT[3]: return "tail3"
        return "fluke"
    return R, bone_x

def trunk(ST, head_x, XT, color, k, step, ov=None, neck=None, rf=None, pat=None):
    """the trunk tubes, one a bone; rf(top, bottom, half width) -> radius (default: between the half width and the
    half height). Returns (shapes, back(x), belly(x), surf_z(x, y))"""
    rf = rf or (lambda t, b, w: w + 0.4 * ((t - b) / 2 - w))
    cuts = [ST[0][0] + 0.01, head_x] + ([neck] if neck is not None else []) + list(XT) + [ST[-1][0]]
    bones = ["head"] + (["neck"] if neck is not None else []) + ["body", "tail1", "tail2", "tail3", "fluke"]
    sh = trunk_tubes(ST, cuts, bones, color, step=step, ov=ov if ov is not None else step, k=k, rfun=rf, pat=pat)
    def tube(x):
        t, b, w = smooth(ST, x); return (t + b) / 2, rf(t, b, w)
    back = lambda x: sum(tube(x))
    belly = lambda x: tube(x)[0] - tube(x)[1]
    def surf_z(x, y, out=0.0):
        yc, r = tube(x); return math.sqrt(max(0.0, r * r - (y - yc) ** 2)) + out
    return sh, back, belly, surf_z

def keels(bone_x, back, belly, xs_d, xs_v, h, k, color, stop):
    """the tail stock's keels above and below (flatten it from the side), ending short of the flukes' joint `stop`"""
    out = []
    for i, x in enumerate(xs_d):
        x2 = max(x - 2 * h, stop)
        out.append(S("tube", id=f"keelD{i}", bone=bone_x(x), pts=[[x + 2 * h, back(x + 2 * h) - h, 0, h], [x2, back(x2) - h * 0.8, 0, h * 0.8]], k=k, color=color))
    for i, x in enumerate(xs_v):
        x2 = max(x - 2 * h, stop)
        out.append(S("tube", id=f"keelV{i}", bone=bone_x(x), pts=[[x + 2 * h, belly(x + 2 * h) + h, 0, h], [x2, belly(x2) + h * 0.8, 0, h * 0.8]], k=k, color=color))
    return out

def paint(id, c, r, color, k=0.02, kc=None, rot=None, mirror=True, bone=None, when=None):
    p = S("ell", id=id, bone=bone, c=c, r=r, k=k, kc=kc if kc is not None else k * 2.5, color=color, op="paint", mirror=True if mirror else None, when=when)
    if rot: p["rot"] = rot
    return p

def wet(sh, w):
    for p in sh:
        if p.get("op") not in ("sub", "paint"): p["wet"] = w
    return sh

def save(path, d):
    write_to(path, d)

def shot(path, name, views="side,q,head,front"):
    import subprocess
    os.makedirs(OUT, exist_ok=True)
    r = subprocess.run([sys.executable, os.path.join(HERE, "..", "..", "dozen", "cshot.py"), path, name, OUT, views], capture_output=True, text=True, timeout=900)
    print(r.stdout[-1500:], r.stderr[-1500:])
