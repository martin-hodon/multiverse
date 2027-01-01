# THE BALD UAKARI (Cacajao calvus; 2026-12-21, rework/living3/uakari.py): written whole on its own rig in its standing pose
# with mammalsA/aprim.py (imported) at the macaque's size (bigmam/macaque.py's rig, its plan), then scaled K. What makes it
# an uakari: the HEAD BALD and BRIGHT RED -- crown, temples and face all bare scarlet skin, the skull broad (big temple
# muscles), small bare ears, a short muzzle, amber eyes deep under the brow; the body in a LONG SHAGGY COAT of loose hair
# hanging from the back, flanks and limbs; a SHORT, bushy, stubby tail (a third of the body: the only short-tailed New
# World monkey). The white uakari pale buff-white, the red uakari chestnut-red. Flooded forests of the upper Amazon.
import math, sys, os, json, random
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mammalsA"))
from aprim import *                                   # noqa: F401,F403
sys.path.insert(0, os.path.join(CG, "dozen")); import dlib
sys.path.insert(0, HERE); from l3lib import index, check, face
from primlib import hanging_locks, strands
from coatlib import lying_locks

N = "bald-uakari"
K = 0.86         # the macaque's size x K (~0.43 m head and body, the tail ~0.16 m, ~3 kg)
DY = -0.065   # (lower on its legs than the macaque: the shaggy coat nearly to the knees)
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 26, "graze": 0.3, "shy": 6, "print": "paw",
    "rear": [-0.12, 0.35 + DY, 0, 0.13, 0.1, 0.1], "front": [0.08, 0.37 + DY, 0, 0.14, 0.11, 0.1],
    "neck": [0.18, 0.4 + DY, 0, 0.24, 0.43 + DY, 0, 0.055, 0.05],
    "head": [0.27, 0.45 + DY, 0, 0.055],
    "muzzle": [0.29, 0.43 + DY, 0, 0.36, 0.415 + DY, 0, 0.034, 0.026], "nose": [0.365, 0.425 + DY, 0, 0.008],
    "eyes": [0.318, 0.46 + DY, 0.016, 0.006],
    "legs": {"front": [0.12, 0.34 + DY, 0.07, 0.13], "hind": [-0.15, 0.33 + DY, 0.065, 0.12], "radii": [0.034, 0.026, 0.019],
             "foot": [0.035, 0.02, 0.02], "kneeF": -1, "kneeH": 1, "bend": [1.02, 1.06], "toe": 0.02},
    "tail": {"path": [[-0.24, 0.37 + DY], [-0.29, 0.375 + DY], [-0.33, 0.345 + DY], [-0.35, 0.3 + DY]], "r1": 0.017, "r2": 0.012, "sway": 10, "speed": 0.7},
    "gaits": {"walk": {"offsets": DIAG}},
}
open(MAM + N + ".json", "w").write(dumps({"name": N, "_about": "(rig)", **RIG, "c": {"body": "#806040"}}))
index("creatures/mammals/" + N, "creatures/mammals/")   # (t_frames reads only indexed species)
F = frames(N, RIG)
S = []
H = "@body"
y0 = DY
# ---- the trunk: compact, under its shaggy coat
S += [
  ell("chest", [0.07, 0.37 + y0, 0], [0.115, 0.095, 0.08], H, k=0.035, rot=[0, 0, 8], hair=1),
  ell("shoulder", [0.12, 0.41 + y0, 0], [0.068, 0.05, 0.082], H, k=0.03, hair=1),
  ell("loin", [-0.04, 0.37 + y0, 0], [0.11, 0.075, 0.078], H, k=0.035, rot=[0, 0, -2], hair=1),
  ell("belly", [0.0, 0.325 + y0, 0], [0.09, 0.035, 0.055], "@belly", k=0.03, kc=0.02),
  ell("rump", [-0.14, 0.355 + y0, 0], [0.08, 0.075, 0.08], H, k=0.035, rot=[0, 0, -10], hair=1),
]
# ---- the BALD RED HEAD: a broad bare skull (the temples bulging), small bare ears, a short muzzle, amber eyes deep set
S += [
  ell("neck", [0.21, 0.41 + y0, 0], [0.058, 0.055, 0.05], H, k=0.03, bone="neck", hair=1),
  ell("ruff", [0.215, 0.405 + y0, 0], [0.045, 0.06, 0.062], H, k=0.025, kc=0.015, bone="neck", hair=1),
  ell("cranium", [0.27, 0.468 + y0, 0], [0.05, 0.048, 0.05], "@skin", k=0.022, bone="head"),
  ell("temple", [0.262, 0.47 + y0, 0.026], [0.036, 0.034, 0.026], "@skin", k=0.016, kc=0.01, mirror=True, bone="head"),
  ell("crownDk", [0.262, 0.505 + y0, 0], [0.04, 0.02, 0.032], "@skinDk", kc=0.012, op="paint", bone="head"),
  ell("face", [0.302, 0.452 + y0, 0], [0.026, 0.032, 0.034], "@skin", k=0.014, kc=0.008, bone="head"),
  cone("brow", [0.318, 0.472 + y0, 0.02], [0.318, 0.472 + y0, -0.02], 0.0085, 0.0085, "@skin", k=0.006, kc=0.004, bone="head"),
  ell("muzzle", [0.322, 0.428 + y0, 0], [0.024, 0.022, 0.024], "@skin", k=0.012, kc=0.006, bone="head"),
  ell("nose", [0.338, 0.44 + y0, 0], [0.006, 0.008, 0.012], "@skinDk", k=0.003, kc=0.002, bone="head"),
  ell("nostril", [0.342, 0.437 + y0, 0.005], [0.0025, 0.0035, 0.003], "@nostril", k=0.0012, kc=0.001, mirror=True, bone="head"),
  ell("lip", [0.334, 0.418 + y0, 0], [0.013, 0.007, 0.016], "@skinDk", k=0.005, kc=0.003, bone="head"),
  ell("mouth", [0.338, 0.421 + y0, 0], [0.01, 0.002, 0.014], "@nostril", kc=0.0015, op="paint", bone="head"),
  ell("jaw", [0.31, 0.41 + y0, 0], [0.028, 0.015, 0.026], "@skin", k=0.01, kc=0.006, bone="head"),
  ell("beard", [0.3, 0.395 + y0, 0], [0.026, 0.016, 0.03], H, k=0.01, kc=0.008, bone="head", hair=1),
  ear("ear", [0.258, 0.462 + y0, 0.048], [-0.15, 0.3, 1], [-0.25, 1, 0], 0.014, 0.011, "@skinDk", "@skin", cup=0.45, tip=0.7),
]
S += monkey_limbs(F, 0.62, thick=1.5, fur={"hair": 1})
# ---- the SHORT bushy tail
P = RIG["tail"]["path"]
S += [cone("tailRoot", [-0.21, 0.36 + y0, 0], [P[0][0] + 0.005, P[0][1], 0], 0.026, 0.022, H, k=0.01, kc=0.006, bone="tail", hair=1)]
S += [sweep_tail(P, lambda g: 0.024 - 0.004 * g + 0.006 * math.sin(math.pi * g), "@body", n=14, hair=1, end="round")]
# ---- the LONG SHAGGY COAT: loose locks hanging from the back and flanks (several rows), from the shoulders and the hips
rng = random.Random(5)
def sect(x):   # the trunk's cross-section (standing pose): top y, half-height, half-width
    if x > 0.17: return 0.43 + y0 + (x - 0.17) * 0.5, 0.05, 0.055
    if x > -0.06: return 0.458 + y0, 0.085, 0.086
    return 0.458 + y0 + (x + 0.06) * 0.4, 0.08, 0.08
env = lambda x: 0.155 + 0.03 * math.sin(math.pi * max(0.0, min(1.0, (0.2 - x) / 0.42)))
S += strands(lying_locks("coat", rng, sect, 0.24, -0.22, ((0.1, 0.004, 1.0), (0.42, 0.008, 0.95), (0.75, 0.012, 0.85), (1.05, 0.016, 0.72), (1.3, 0.02, 0.6)),
                 env, ["@body", "@coatT", "@body", "@coatD"], bone=lambda x: "neck" if x > 0.19 else "body", n=30, r0=0.0085, hair=1),
             n=7, sides=4, far_every=3)   # (strands: 300 lock horns were 136k of its 148k near triangles)
cols = {"body": "#ddd0b6", "belly": "#c8b89a", "skin": "#d8283a", "skinDk": "#b01e2e", "nostril": "#2a0a0c", "hand": "#3a2a26",
        "tail": "#ddd0b6", "coatT": "#ece2cc", "coatD": "#c8b898", "eye": "#b07a28", "lid": "#a01a28", "leg": "#ddd0b6", "foot": "#3a2a26"}
eyes = {"at": [0.322, 0.46 + y0, 0.0155], "from": [0.28, 0.46 + y0, 0.009], "r": 0.0062, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.7, "socket": 1.2}
about = ("THE BALD UAKARI (Cacajao calvus; 2026-12-21, code/tools/creaturegen/rework/living3/uakari.py, written whole on its own rig in its "
         "standing pose with mammalsA/aprim.py at the macaque's size, then scaled 0.86): ~0.43 m head and body, the tail ~0.16 m. "
         "The HEAD BALD and BRIGHT SCARLET -- crown, temples and face bare red skin on a broad skull, small bare ears, a short muzzle, "
         "amber eyes under the brow; the body in a LONG SHAGGY COAT of loose hanging hair; a SHORT bushy tail. Flooded forests of the "
         "upper Amazon. Coats: white uakari (pale buff-white), red uakari (chestnut).")
coats = [{"name": "white"}, {"name": "white"},
         {"name": "red", "body": "#a85428", "coatT": "#c06a34", "coatD": "#8a4220", "tail": "#a85428", "leg": "#a85428", "belly": "#8e4824"}]
build(N, RIG, about, cols, S, eyes=eyes, extra={"coats": coats},
      mesh={"cell": 0.0042, "tris": [8000, 2400], "focus": {"head": 5, "footFL": 3, "footFR": 3, "footHL": 3, "footHR": 3}})
d = read(MAM + N + ".json")
dlib.scale_def(d, K)
d["tail"]["path"] = [[round(x * K, 4), round(y * K, 4)] for x, y in d["tail"]["path"]]
d["sculpt"]["mesh"]["cell"] = round(0.0042 * K, 4)
open(MAM + N + ".json", "w").write(dumps(d))
check("creatures/mammals/" + N)
if "--shot" in sys.argv:
    face("creatures/mammals/" + N, N, 0.27, 0.36, 0.26, views="side,q", look=(1.5, 0.3, 1.2))
