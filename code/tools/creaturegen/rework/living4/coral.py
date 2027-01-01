# CORAL (2026-12-21, rework/living4/coral.py), written whole with rework/sea2/sl.py (imported) the way sea_urchin.py is:
# a STONY CORAL colony (Scleractinia) for the reefs -- the STAGHORN CORAL (Acropora cervicornis), and as a coat (params
# `brain`) a BRAIN CORAL (Diploria / Platygyra). Authored at unit width, scaled to 0.6 m.
#  STAGHORN: a thicket of cylindrical BRANCHES from a crusted base on the rock, forking again and again into antler-like
#   tines, each round in section and BLUNT at the end, the growing TIPS paler (the axial corallite), the surface pocked
#   with the little cups of the polyps (`mottle`); tan to golden brown.
#  BRAIN CORAL: a low round DOME, its surface wound with MEANDERING GROOVES and ridges (the valleys the polyps share),
#   greenish tan with darker valleys.
# Not an animal that moves: a fixed colony (`print: none`, no bones that sway).
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sea2"))
from sl import S, Rig, scale_rig, write, add, sub, mul, norm   # noqa: E402
import l4lib   # noqa: E402
l4lib.OUT = "/home/martin/store/apps/multiverse/temp/shots/living5/"

L = 0.6
rng = random.Random(21)
sh = []
# ---- STAGHORN: the base crust, then branches forking (tubes in the sculpt), blunt pale tips
sh.append(S("ell", id="crust", c=[0, 0.02, 0], r=[0.22, 0.05, 0.2], k=0.03, color="@body", pat="mottle", when="staghorn"))
nb = [0]
def branch(p, d, r, depth, length):
    """a branch from p along d (unit), radius r: a gently bending tube, then (depth > 0) two or three forks"""
    pts = [p + [r]]; q = list(p); dd = list(d)
    m = 4
    for k in range(m):
        dd = norm([dd[0] + rng.uniform(-0.15, 0.15), dd[1] + 0.06 + rng.uniform(-0.05, 0.08), dd[2] + rng.uniform(-0.15, 0.15)])
        q = add(q, mul(dd, length / m))
        pts.append([round(v, 4) for v in q] + [round(r * (1 - 0.18 * (k + 1) / m), 4)])
    i = nb[0]; nb[0] += 1
    sh.append(S("tube", id=f"br{i}", pts=pts, k=round(r * 0.6, 4), color="@body", pat="mottle", when="staghorn"))
    if depth == 0 or rng.random() < 0.12:
        tip = pts[-1]
        sh.append(S("ell", id=f"tip{i}", c=tip[:3], r=[tip[3] * 1.05] * 3, k=round(tip[3] * 0.5, 4), color="@tip", when="staghorn"))
        sh.append(S("ell", id=f"tipP{i}", c=sub(tip[:3], mul(dd, tip[3] * 0.8)), r=[tip[3] * 1.5] * 3, k=0.001, kc=round(tip[3] * 0.6, 4),
                    color="@tip", op="paint", when="staghorn"))
        return
    nf = rng.choice((2, 2, 3))
    for j in range(nf):
        a = 2 * math.pi * j / nf + rng.uniform(0, 1.5)
        side = norm([math.cos(a), 0, math.sin(a)])
        nd = norm(add(mul(dd, 0.75), mul(side, 0.55)))
        branch(pts[-1][:3], nd, r * 0.82, depth - 1, length * rng.uniform(0.7, 0.9))
for j in range(6):
    a = 2 * math.pi * j / 6 + rng.uniform(-0.3, 0.3)
    tilt = rng.uniform(0.45, 0.8)
    d0 = norm([math.cos(a) * tilt, 1.0, math.sin(a) * tilt])
    branch([0.05 * math.cos(a), 0.02, 0.05 * math.sin(a)], d0, 0.034, 3, rng.uniform(0.17, 0.22))
# ---- BRAIN CORAL: a low dome, meandering grooves wound over it (paint valleys along random walks on the surface)
A, B = 0.48, 0.3
sh.append(S("ell", id="dome", c=[0, 0.0, 0], r=[A, B, A], k=0.02, color="@body", when="brain"))
sh.append(S("ell", id="domeBase", c=[0, 0.02, 0], r=[A * 1.02, 0.06, A * 1.02], k=0.04, color="@body", when="brain"))
def on_dome(th, ph):
    st = math.sin(th)
    return [A * st * math.cos(ph), B * math.cos(th), A * st * math.sin(ph)]
g = 0
for w in range(48):
    th = math.acos(rng.uniform(0.15, 1.0)); ph = rng.uniform(0, 2 * math.pi); hd = rng.uniform(0, 2 * math.pi)
    for k in range(15):
        p = on_dome(th, ph)
        sh.append(S("ell", id=f"groove{g}", c=[round(v, 4) for v in p], r=[0.017, 0.017, 0.017], k=0.001, kc=0.004, color="@groove", op="paint", when="brain"))
        g += 1
        hd += rng.uniform(-0.9, 0.9)
        th = min(1.45, max(0.05, th + 0.045 * math.cos(hd))); ph += 0.045 * math.sin(hd) / max(0.2, math.sin(th))
R = Rig()
R.add("body", None, [0, 0, 0], shape={"shape": "sphere", "size": {"r": 0.4}})
d = {
    "name": "coral",
    "_about": ("STONY CORAL (Scleractinia; 2026-12-21, code/tools/creaturegen/rework/living4/coral.py, with rework/sea2/sl.py): a fixed colony "
               "0.6 m across for the reef floor -- the STAGHORN CORAL, Acropora cervicornis: a thicket of %d round BRANCHES (sculpt tubes) "
               "forking from a crusted base into antler-like tines, BLUNT, the growing TIPS paler, the surface pocked (`mottle`), tan to "
               "golden brown; and as a coat (params `brain`) a BRAIN CORAL: a low round DOME wound with MEANDERING GROOVES (paint valleys), "
               "greenish tan. No bones that sway (`print: none`). Coats: tan staghorn, golden staghorn, bleached staghorn, brain coral, "
               "green brain coral. Region: mesoamerica (the Caribbean reefs: Belize, Yucatan); the Indo-Pacific's reefs; mediterranean "
               "only for its cold-water kin (Cladocora).") % nb[0],
    "kind": "parts",
    "facet": False,
    "flags": {"print": "none"},
    "params": {"staghorn": True, "brain": False},
    "colors": {"body": "#b8956a", "tip": "#eadfc8", "groove": "#6e5e3a"},
    "coats": [{"name": "tan staghorn"}, {"name": "tan staghorn"},
              {"name": "golden staghorn", "body": "#c8a04a", "tip": "#f0e4b8"},
              {"name": "bleached staghorn", "body": "#e4ddd0", "tip": "#f6f2ea"},
              {"name": "brain coral", "params": {"staghorn": False, "brain": True}, "body": "#b4a46a", "groove": "#6a5c34"},
              {"name": "green brain coral", "params": {"staghorn": False, "brain": True}, "body": "#8a9a5a", "groove": "#4a5a30"}],
    "parts": scale_rig(R.parts, L),
}
write("coral", L, d, sh, None, cell=0.01, tris=(7000, 2000))
l4lib.finish("creatures/sea/coral", "creatures/sea/", views="side,q,top")
if "--shot" in sys.argv: l4lib.shot("creatures/sea/coral", "coral_brain", "q,side", dress={"coat": 4})
