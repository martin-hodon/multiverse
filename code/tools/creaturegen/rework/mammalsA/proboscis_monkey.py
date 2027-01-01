# THE PROBOSCIS MONKEY (2026-12-19, rework/mammalsA): Nasalis larvatus, the adult male, written whole on its own rig in
# its standing pose (aprim.build, the sc/prim/gen way) at a vervet's size and then scaled 1.4 (dlib.scale_def). What
# makes it a proboscis monkey: the male's huge, PENDULOUS NOSE -- a fleshy cucumber hanging from between the eyes down over
# the mouth; a small round head with a bare pink-orange face and close-set eyes, a thick CREAM RUFF round the cheeks and
# throat, an orange-red crown and a red-brown cape over the shoulders and back; a big POT BELLY; GREY limbs, a pale grey
# rump and a LONG pale tail hanging behind (as long as head and body). Variant `female`: .6 the size, a small, upturned,
# pointed nose, the ruff thinner.
import math, sys, os
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aprim import *
sys.path.insert(0, os.path.join(CG, "dozen")); import dlib

N = "proboscis-monkey"
K = 1.4          # the whole written at a vervet's size, then scaled K
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 22, "graze": 0.35, "shy": 7, "print": "paw",
    "rear": [-0.11, 0.37, 0, 0.12, 0.085, 0.08], "front": [0.08, 0.385, 0, 0.12, 0.085, 0.075],
    "neck": [0.17, 0.415, 0, 0.225, 0.445, 0, 0.05, 0.045],
    "head": [0.255, 0.465, 0, 0.046],
    "muzzle": [0.275, 0.445, 0, 0.31, 0.43, 0, 0.025, 0.02], "nose": [0.34, 0.41, 0, 0.012],
    "eyes": [0.292, 0.472, 0.012, 0.005],
    "legs": {"front": [0.12, 0.36, 0.062, 0.17], "hind": [-0.15, 0.35, 0.06, 0.165], "radii": [0.03, 0.022, 0.016],
             "foot": [0.03, 0.017, 0.017], "kneeF": -1, "kneeH": 1, "bend": [1.02, 1.07], "toe": 0.02},
    "tail": {"path": [[-0.215, 0.39], [-0.285, 0.41], [-0.35, 0.37], [-0.385, 0.27], [-0.395, 0.15], [-0.39, 0.06]], "r1": 0.016, "r2": 0.011, "sway": 8, "speed": 0.45},
    "gaits": {"walk": {"offsets": DIAG}},
    "params": {"male": True, "female": False},
}
F = frames(N, RIG)
S = []
H, FC = "@body", "@face"
ag = {"pat": "agouti"}

# ---- the trunk: the red-brown cape over the shoulders and back, the POT BELLY, a pale grey rump
S += [
  ell("chest", [0.07, 0.39, 0], [0.11, 0.085, 0.075], H, k=0.03, rot=[0, 0, 6], **ag),
  ell("shoulder", [0.11, 0.425, 0], [0.065, 0.045, 0.078], "@cape", k=0.025, **ag),
  ell("cape", [0.02, 0.43, 0], [0.12, 0.04, 0.07], "@cape", k=0.03, kc=0.02, rot=[0, 0, -4], **ag),
  ell("loin", [-0.05, 0.39, 0], [0.1, 0.068, 0.07], H, k=0.03, **ag),
  ell("belly", [-0.005, 0.335, 0], [0.12, 0.062, 0.078], "@belly", k=0.035, kc=0.025),
  ell("paunch", [0.0, 0.33, 0.02], [0.08, 0.05, 0.06], "@belly", k=0.03, kc=0.02, mirror=True),
  ell("rump", [-0.135, 0.38, 0], [0.072, 0.07, 0.072], "@rump", k=0.03, rot=[0, 0, -10], **ag),
  ell("rumpW", [-0.19, 0.39, 0], [0.04, 0.05, 0.05], "@white", kc=0.02, op="paint"),
]
# ---- the head: small and round, the bare face, the cream ruff, the orange crown; the male's hanging nose
S += [
  ell("neck", [0.2, 0.425, 0], [0.052, 0.05, 0.045], "@cape", k=0.025, bone="neck", **ag),
  ell("ruff", [0.225, 0.43, 0], [0.04, 0.045, 0.055], "@ruff", k=0.02, kc=0.015, bone="neck", hair=0.9),
  ell("cranium", [0.252, 0.475, 0], [0.045, 0.043, 0.041], "@crown", k=0.02, bone="head", **ag),
  ell("crown", [0.245, 0.505, 0], [0.038, 0.014, 0.032], "@crown", k=0.016, kc=0.01, rot=[0, 0, -10], bone="head", **ag),
  # the ruff round the face: thick cream cheek hair swept back and down to the throat
  ell("cheekRuff", [0.254, 0.45, 0.034], [0.026, 0.032, 0.015], "@ruff", k=0.014, kc=0.01, rot=[0, -20, -10], mirror=True, bone="head", hair=0.9),
  ell("throatRuff", [0.262, 0.425, 0], [0.032, 0.025, 0.036], "@ruff", k=0.014, kc=0.012, bone="head", hair=0.9),
  ell("face", [0.285, 0.465, 0], [0.025, 0.031, 0.028], FC, k=0.012, kc=0.006, bone="head"),
  cone("brow", [0.3, 0.481, 0.015], [0.3, 0.481, -0.015], 0.006, 0.006, FC, k=0.005, kc=0.004, bone="head"),
  ell("browH", [0.283, 0.493, 0], [0.024, 0.01, 0.03], "@crown", k=0.01, kc=0.005, rot=[0, 0, -12], bone="head", **ag),
  ell("muzzle", [0.302, 0.438, 0], [0.024, 0.019, 0.021], FC, k=0.01, kc=0.006, bone="head"),
  ell("lip", [0.317, 0.425, 0], [0.012, 0.006, 0.014], "@lip", k=0.005, kc=0.003, bone="head"),
  ell("mouth", [0.322, 0.428, 0], [0.008, 0.0016, 0.011], "@nostril", kc=0.001, op="paint", bone="head"),
  ell("jaw", [0.296, 0.423, 0], [0.025, 0.013, 0.02], FC, k=0.008, kc=0.005, bone="head"),
  # the MALE's nose: a fleshy cucumber from between the eyes, hanging down over the mouth
  tube("noseM", [[0.3, 0.462, 0, 0.006], [0.312, 0.455, 0, 0.009], [0.326, 0.442, 0, 0.0125], [0.336, 0.426, 0, 0.0155],
                 [0.339, 0.41, 0, 0.0165], [0.335, 0.398, 0, 0.0135], [0.329, 0.393, 0, 0.008]], "@nose", k=0.004, kc=0.004, bone="head", when="male"),
  ell("nostrilM", [0.327, 0.398, 0.0045], [0.0045, 0.0022, 0.003], "@nostril", k=0.001, kc=0.001, rot=[0, 0, 25], mirror=True, bone="head", when="male"),
  # the FEMALE's: small, pointed and turned up
  cone("noseF", [0.304, 0.458, 0], [0.322, 0.446, 0], 0.0075, 0.0055, "@nose", k=0.004, kc=0.003, bone="head", when="female"),
  sph("noseFtip", [0.324, 0.449, 0], 0.0052, "@nose", k=0.003, kc=0.002, bone="head", when="female"),
  ell("nostrilF", [0.322, 0.443, 0.0028], [0.002, 0.0018, 0.0018], "@nostril", k=0.001, kc=0.001, mirror=True, bone="head", when="female"),
  ear("ear", [0.243, 0.478, 0.038], [-0.2, 0.35, 1], [-0.25, 1, 0], 0.016, 0.012, "@ear", "@earIn", cup=0.45, tip=0.7),
]
S += monkey_limbs(F, 0.62, H="@limb", HAND="@hand", thick=1.22, fingers=1.15)
# ---- the tail: LONG, pale grey, hanging behind
P = RIG["tail"]["path"]
S += [cone("tailRoot", [-0.19, 0.38, 0], [P[0][0] + 0.005, P[0][1], 0], 0.022, 0.016, "@rump", k=0.008, kc=0.005, bone="tail", **ag)]
S += [sweep_tail(P, lambda g: 0.0145 - 0.006 * g, "@tail", n=30, pat="agouti", thin=3)]

cols = {"body": "#b0703e", "cape": "#9c5430", "crown": "#b8642e", "belly": "#e0d2b4", "ruff": "#e2d6b8", "rump": "#b0aa9e", "white": "#e8e4dc",
        "limb": "#8c887f", "face": "#d8a07c", "nose": "#d8946e", "lip": "#c88a6c", "nostril": "#2a1410", "ear": "#7a5a48", "earIn": "#a07c66",
        "hand": "#4e4844", "tail": "#b8b2a6", "eye": "#5a3a1a", "lid": "#8a5a44", "leg": "#8c887f", "foot": "#4e4844"}
eyes = {"at": [0.297, 0.474, 0.0125], "from": [0.262, 0.474, 0.007], "r": 0.0055, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.7, "socket": 1.2}
about = ("THE PROBOSCIS MONKEY (2026-12-19, code/tools/creaturegen/rework/mammalsA/proboscis_monkey.py, written whole on its own rig in its "
         "standing pose at a vervet's size, then scaled 1.4): the adult male, ~0.7 m head and body, the tail ~0.7 m. The male's huge "
         "PENDULOUS NOSE hanging from between the eyes down over the mouth; a small round head, the bare pink-orange face, a thick "
         "CREAM RUFF round cheeks and throat, an orange-red crown, a red-brown cape over shoulders and back; a big POT BELLY; GREY "
         "limbs, dark hands and feet, a pale grey rump and a LONG pale tail hanging behind. Variant `female`: .6 the size, a small "
         "upturned pointed nose. Coats: orange, paler buff.")
coats = [{"name": "orange"}, {"name": "orange"},
         {"name": "pale buff", "body": "#c08a58", "cape": "#a8683c", "crown": "#c47a44"}]
variants = {"female": {"scale": 0.6, "params": {"male": False, "female": True}, "colors": {"cape": "#a86a40", "crown": "#b8784a"}}}
build(N, RIG, about, cols, S, eyes=eyes, extra={"coats": coats, "variants": variants},
      mesh={"cell": 0.004, "tris": [7600, 2400], "focus": {"head": 6, "footFL": 3, "footFR": 3, "footHL": 3, "footHR": 3}})

# ---- the whole at K: a proboscis monkey is a large monkey (a male ~20 kg)
d = read(MAM + N + ".json")
dlib.scale_def(d, K)
d["tail"]["path"] = [[round(x * K, 4), round(y * K, 4)] for x, y in d["tail"]["path"]]
d["sculpt"]["mesh"]["cell"] = round(0.004 * K, 4)
open(MAM + N + ".json", "w").write(dumps(d))
print("scaled", K)
