# THE GOLDEN LION TAMARIN (Leontopithecus rosalia; 2026-12-21, rework/living3/tamarin.py): written whole on its own rig in
# its standing pose with mammalsA/aprim.py (imported) at a vervet's size, then scaled K (the spider monkey's way). What
# makes it a lion tamarin: a SMALL squirrel-sized monkey (25 cm head-body) going on all fours along branches, a long
# body on short limbs; brilliant ORANGE-GOLD silky fur; a full MANE -- long hair from the crown, cheeks and throat swept
# back over the shoulders -- framing a small DARK BARE FLAT FACE with a short muzzle and dark eyes; long slim hands with
# CLAW-LIKE NAILS (tegulae: it clings to bark like a squirrel), the fingers partly webbed; a long furred tail, not
# prehensile, hanging down behind. Coats: golden lion tamarin; golden-headed (black, the mane, forearms and tail base
# gold); black lion tamarin (black, the rump and thighs gold).
import math, sys, os, json, random
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mammalsA"))
from aprim import *                                   # noqa: F401,F403
sys.path.insert(0, os.path.join(CG, "dozen")); import dlib
sys.path.insert(0, HERE); from l3lib import index, check, face
from primlib import lock

N = "golden-lion-tamarin"
K = 0.6          # written at a vervet's size, then scaled K (~0.25 m head and body, the tail ~0.35 m, 0.6 kg)
TP = [[-0.19, 0.28], [-0.25, 0.275], [-0.31, 0.235], [-0.345, 0.16], [-0.355, 0.08], [-0.345, 0.025], [-0.31, 0.0]]
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 50, "graze": 0.3, "shy": 8, "print": "paw",
    "rear": [-0.11, 0.27, 0, 0.1, 0.08, 0.072], "front": [0.08, 0.29, 0, 0.1, 0.085, 0.075],
    "neck": [0.14, 0.32, 0, 0.18, 0.35, 0, 0.042, 0.04],
    "head": [0.215, 0.37, 0, 0.05],
    "muzzle": [0.25, 0.355, 0, 0.272, 0.35, 0, 0.018, 0.014], "nose": [0.278, 0.352, 0, 0.007],
    "eyes": [0.257, 0.38, 0.017, 0.0075],
    "legs": {"front": [0.1, 0.175, 0.055, 0.075], "hind": [-0.12, 0.165, 0.055, 0.07], "radii": [0.02, 0.015, 0.012],
             "foot": [0.03, 0.012, 0.012], "kneeF": -1, "kneeH": 1, "bend": [1.08, 1.14], "toe": 0.02},
    "tail": {"path": TP, "r1": 0.014, "r2": 0.009, "sway": 7, "speed": 0.45},
    "gaits": {"walk": {"offsets": DIAG}},
}
DY = -0.095   # (round 2: the body low on SHORT limbs -- a squirrel's build, not a spider monkey's)
for k in ("rear", "front", "head", "nose", "eyes"): RIG[k][1] += DY
for k in ("neck", "muzzle"): RIG[k][1] += DY; RIG[k][4] += DY
RIG["tail"]["path"] = [[x, y + DY if i < 4 else max(0.0, y + DY * (6 - i) / 3)] for i, (x, y) in enumerate(RIG["tail"]["path"])]; TP = RIG["tail"]["path"]
open(MAM + N + ".json", "w").write(dumps({"name": N, "_about": "(rig)", **RIG, "c": {"body": "#806040"}}))
index("creatures/mammals/" + N, "creatures/mammals/")   # (Frames reads only indexed species)
F = frames(N, RIG)
S = []
B = "@body"
silk = {"hair": 0.9, "pat": "agouti"}
# ---- the trunk: long and slim, a little arched, silky gold
S += [
  ell("chest", [0.06, 0.29, 0], [0.09, 0.075, 0.066], B, k=0.028, rot=[0, 0, 8], **silk),
  ell("shoulder", [0.09, 0.315, 0], [0.055, 0.045, 0.07], "@mane", k=0.024, **silk),
  ell("back", [-0.02, 0.31, 0], [0.13, 0.045, 0.06], B, k=0.028, kc=0.016, **silk),
  ell("loin", [-0.07, 0.28, 0], [0.08, 0.06, 0.064], B, k=0.028, **silk),
  ell("belly", [0.0, 0.255, 0], [0.11, 0.045, 0.058], "@belly", k=0.03, kc=0.02),
  ell("rump", [-0.12, 0.275, 0], [0.06, 0.062, 0.062], "@rump", k=0.026, rot=[0, 0, -10], **silk),
]
# ---- the head: a round skull, the small DARK BARE FLAT FACE, a short muzzle; the mane (below) frames it
S += [
  ell("neck", [0.16, 0.335, 0], [0.045, 0.045, 0.042], "@mane", k=0.02, bone="neck", **silk),
  ell("cranium", [0.21, 0.385, 0], [0.04, 0.038, 0.037], "@mane", k=0.016, bone="head", **silk),
  ell("face", [0.238, 0.376, 0], [0.028, 0.036, 0.031], "@face", k=0.01, kc=0.005, bone="head"),
  ell("brow", [0.247, 0.391, 0], [0.012, 0.006, 0.022], "@face", k=0.004, kc=0.002, bone="head"),
  ell("muzzle", [0.258, 0.358, 0], [0.015, 0.013, 0.015], "@face", k=0.006, kc=0.003, bone="head"),
  ell("noseP", [0.27, 0.364, 0], [0.004, 0.005, 0.009], "@face", k=0.002, kc=0.0015, bone="head"),
  ell("nostril", [0.2735, 0.362, 0.003], [0.0015, 0.0013, 0.002], "@nostril", k=0.001, kc=0.001, mirror=True, bone="head"),
  ell("mouth", [0.268, 0.351, 0], [0.006, 0.0012, 0.009], "@nostril", kc=0.001, op="paint", bone="head"),
  ell("jaw", [0.252, 0.348, 0], [0.014, 0.008, 0.013], "@face", k=0.005, kc=0.003, bone="head"),
  ear("ear", [0.205, 0.388, 0.03], [-0.25, 0.2, 1], [-0.25, 1, 0], 0.009, 0.008, "@face", "@face", cup=0.45, tip=0.7),
]
# ---- the MANE: long silky locks from a ring round the face (crown, cheeks, throat) swept BACK over the neck and
#      shoulders, a fluffy base under them
S += [ell("maneBase", [0.176, 0.374, 0], [0.04, 0.062, 0.064], "@mane", k=0.024, kc=0.014, bone="head", hair=1.0, fleece={"amp": 0.0028, "size": 0.0065}),
      ell("maneCheek", [0.188, 0.358, 0.034], [0.026, 0.042, 0.024], "@mane", k=0.016, kc=0.01, rot=[0, 0, -20], bone="head", mirror=True, hair=1.0, fleece={"amp": 0.0028, "size": 0.0065}),
      ell("maneNape", [0.165, 0.36, 0], [0.055, 0.056, 0.06], "@mane", k=0.022, kc=0.012, bone="neck", hair=1.0, fleece={"amp": 0.0028, "size": 0.0065}),
      ell("maneMantle", [0.12, 0.33, 0], [0.07, 0.05, 0.07], "@mane", k=0.024, kc=0.014, rot=[0, 0, 12], hair=1.0, fleece={"amp": 0.0028, "size": 0.0065}),
      ell("maneThroat", [0.2, 0.322, 0], [0.04, 0.03, 0.04], "@mane", k=0.016, kc=0.01, bone="neck", hair=1.0, fleece={"amp": 0.0028, "size": 0.0065})]
rng = random.Random(11)
FC = [0.206, 0.372, 0.0]   # the ruff's front: the locks rooted on two rings round the face, swept back and out
for row, (R, n, L0, dx) in enumerate(()):   # (round 3: no stiff locks -- they read as a crest; the ruff and mantle are fleece)
    for i in range(n):
        a = -math.pi * 0.7 + math.pi * 1.4 * (i + 0.5 * row) / (n - 1 + 0.5 * row)
        ry, rz = math.sin(a), math.cos(a)
        root = [FC[0] + dx - 0.008, FC[1] + ry * R, FC[2] + rz * R]
        L = L0 * (0.8 + 0.4 * rng.random())
        out = [0.0, ry, rz]
        pts = [[root[0] + 0.008, root[1] - ry * 0.008, root[2] - rz * 0.008], root,
               [root[0] - L * 0.4, root[1] + ry * L * 0.1 - L * 0.06, root[2] + rz * L * 0.12],
               [root[0] - L * 0.72, root[1] + ry * L * 0.1 - L * 0.22, root[2] + rz * L * 0.16],
               [root[0] - L * 0.95, root[1] + ry * L * 0.08 - L * 0.4, root[2] + rz * L * 0.18]]
        S += [lock(f"mane{row}_{i}", pts, 0.005 * (0.8 + 0.4 * rng.random()), r1=0.001, color="@mane", bone="head" if ry > -0.4 else "neck", up=nrm(out), aspect=0.45)]
for sh in S:   # (round 2) everything drawn so far carried down DY with the rig
    if "c" in sh: sh["c"][1] += DY
    if sh.get("type") == "horn": sh["pts"] = [[p[0], p[1] + DY, p[2], p[3]] for p in sh["pts"]]
    for k in ("root", "edge"):
        if k in sh: sh[k] = [[p[0], p[1] + DY, p[2]] for p in sh[k]]
# ---- the LIMBS: aprim's monkey limbs slim, long hands; CLAW-LIKE NAILS on the fingers and toes
LIM = monkey_limbs(F, 0.36, H=B, HAND="@hand", fur=silk, thick=1.15, fingers=1.5)
S += [s for s in LIM if s["id"] not in ("delt", "thigh")]
hp, kn = F.J("legHLu"), F.J("legHLl")   # (aprim's thigh ellipsoid is a baboon's: a tube hip to knee here)
S += [tube("thigh", [add(hp, [0.01, 0.012, 0]) + [0.036], lerp(hp, kn, 0.4) + [0.036], lerp(hp, kn, 0.8) + [0.028], kn + [0.024]], B, k=0.016, bone="legHLu", mirror=True, **silk)]
for s in LIM:
    if s["id"].startswith(("fing", "toe", "thumb", "hallux")):
        b = s["b"]; a = s["a"]
        d = nrm([b[0] - a[0], 0, b[2] - a[2]])
        S += [{"id": "claw" + s["id"], "type": "horn", "bone": s["bone"], "mirror": True, "color": "@nail",
               "pts": [[b[0] - d[0] * 0.003, b[1] + 0.0015, b[2] - d[2] * 0.003, 0.0026], [b[0] + d[0] * 0.004, b[1] + 0.001, b[2] + d[2] * 0.004, 0.0016],
                       [b[0] + d[0] * 0.008, b[1] - 0.003, b[2] + d[2] * 0.008, 0.0]]}]
# ---- the TAIL: long, furred, not prehensile, hanging down behind
S += [cone("tailRoot", [-0.15, 0.28 + DY, 0], [TP[0][0] + 0.004, TP[0][1], 0], 0.018, 0.015, "@rump", k=0.008, kc=0.005, bone="tail", **silk)]
S += [sweep_tail(TP, lambda g: 0.0135 - 0.004 * g + 0.002 * max(0.0, (g - 0.7) / 0.3), "@tail", n=48, hair=0.9, pat="agouti",
                 bands=[[0.0, 0.35, "@tailBase"], [0.45, 1.0, "@tail"]], bandEdge=0.08, end="round")]

cols = {"body": "#e48a1a", "belly": "#e8a040", "rump": "#e48a1a", "mane": "#f4ac3a", "face": "#3e2a2c", "nostril": "#140c0c",
        "hand": "#d07a18", "nail": "#2a1e1a", "tail": "#d88018", "tailBase": "#e48a1a", "eye": "#3a2010", "lid": "#2a1c1c",
        "leg": "#e48a1a", "foot": "#d07a18"}
eyes = {"at": [0.2585, 0.381 + DY, 0.0165], "from": [0.225, 0.38 + DY, 0.008], "r": 0.0075, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.55, "socket": 1.15}
about = ("THE GOLDEN LION TAMARIN (Leontopithecus rosalia; 2026-12-21, code/tools/creaturegen/rework/living3/tamarin.py, written whole on its "
         "own rig in its standing pose with mammalsA/aprim.py at a vervet's size, then scaled 0.6): ~25 cm head and body, the tail ~35 cm, "
         "0.6 kg. A small squirrel-like monkey on all fours, a long body on short limbs; brilliant ORANGE-GOLD silky fur; a full MANE of "
         "long hair from the crown, cheeks and throat swept back over the shoulders, framing a small DARK BARE FLAT FACE with a short "
         "muzzle; long slim hands and feet with CLAW-LIKE NAILS; a long furred tail hanging down behind. Atlantic coastal forest of "
         "Brazil (Rio de Janeiro). Coats: golden lion tamarin; golden-headed (black, the mane, hands and tail base gold); black lion "
         "tamarin (black, the rump and thighs gold).")
coats = [{"name": "golden lion"}, {"name": "golden lion"},
         {"name": "golden-headed", "body": "#1e1816", "belly": "#2a2220", "rump": "#1e1816", "tail": "#1e1816", "tailBase": "#c88020", "leg": "#1e1816"},
         {"name": "black lion", "body": "#1e1816", "belly": "#2a2220", "mane": "#1e1816", "hand": "#1e1816", "tail": "#1e1816", "rump": "#c8781c",
          "tailBase": "#c8781c", "foot": "#1e1816"}]
build(N, RIG, about, cols, S, eyes=eyes, extra={"coats": coats},
      mesh={"cell": 0.0028, "tris": [8000, 2400], "focus": {"head": 6, "footFL": 3, "footFR": 3, "footHL": 3, "footHR": 3}})
d = read(MAM + N + ".json")
dlib.scale_def(d, K)
d["tail"]["path"] = [[round(x * K, 4), round(y * K, 4)] for x, y in d["tail"]["path"]]
d["sculpt"]["mesh"]["cell"] = round(0.0028 * K, 4)
open(MAM + N + ".json", "w").write(dumps(d))
index("creatures/mammals/" + N, "creatures/mammals/")
check("creatures/mammals/" + N)
if "--shot" in sys.argv:
    face("creatures/mammals/" + N, N, 0.145, 0.165, 0.13, views="side,q", look=(0.6, 0.25, 1.8))
