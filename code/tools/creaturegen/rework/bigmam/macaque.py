# THE MACAQUE (2026-11-21, rework/bigmam): a rhesus macaque male, written whole on its own rig in its standing pose
# (bigB_lib.build, the sc/prim/gen way; the limbs baboon.py's at .66). What makes it a macaque and not a small baboon:
# a STOCKY, compact body on shorter limbs, no mane; a round head with a SHORT muzzle (a third of the baboon's), the
# BARE PINK FACE -- flat, the close-set eyes under a low brow, the nostrils on a short snout, a pink upper lid; small
# rounded ears close to the skull; the crown hair brushed back; grey-brown fur turning golden-orange on the loins and
# rump; pink callosities; a SHORT tail (a quarter of the body) carried drooping in a curve.
import math
from bigB_lib import *

N = "macaque"
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 24, "graze": 0.35, "shy": 7, "print": "paw",
    "rear": [-0.12, 0.35, 0, 0.13, 0.1, 0.1], "front": [0.08, 0.37, 0, 0.14, 0.11, 0.1],
    "neck": [0.18, 0.4, 0, 0.24, 0.43, 0, 0.055, 0.05],
    "head": [0.27, 0.45, 0, 0.055],
    "muzzle": [0.29, 0.43, 0, 0.345, 0.418, 0, 0.034, 0.025], "nose": [0.35, 0.428, 0, 0.008],
    "eyes": [0.318, 0.46, 0.016, 0.006],
    "legs": {"front": [0.12, 0.34, 0.07, 0.165], "hind": [-0.15, 0.33, 0.065, 0.155], "radii": [0.034, 0.026, 0.019],
             "foot": [0.035, 0.02, 0.02], "kneeF": -1, "kneeH": 1, "bend": [1.02, 1.06], "toe": 0.02},
    "tail": {"path": [[-0.24, 0.37], [-0.3, 0.385], [-0.35, 0.36], [-0.38, 0.3]], "r1": 0.018, "r2": 0.011, "sway": 10, "speed": 0.7},
    "gaits": {"walk": {"offsets": DIAG}},
}
# (round 2: lower on its legs -- a stocky macaque, not a stilt-legged baboon: the trunk, head and tail 4 cm down)
DY = -0.04
def _dy(v, idx):
    v = list(v)
    for i in idx: v[i] += DY
    return v
for k_ in ("rear", "front", "head", "nose", "eyes"): RIG[k_] = _dy(RIG[k_], [1])
for k_ in ("neck", "muzzle"): RIG[k_] = _dy(RIG[k_], [1, 4])
RIG["legs"]["front"] = _dy(RIG["legs"]["front"], [1]); RIG["legs"]["hind"] = _dy(RIG["legs"]["hind"], [1])
RIG["legs"]["front"][3] = 0.15; RIG["legs"]["hind"][3] = 0.14
RIG["tail"]["path"] = [[x, y + DY] for x, y in RIG["tail"]["path"]]
F = frames(N, RIG)
S = []
H, FC = "@body", "@face"
ag = {"pat": "agouti"}

# ---- the trunk: compact and deep, the loins and rump golden
S += [
  ell("chest", [0.07, 0.37, 0], [0.12, 0.1, 0.085], H, k=0.035, rot=[0, 0, 8], **ag),
  ell("shoulder", [0.12, 0.41, 0], [0.07, 0.05, 0.085], H, k=0.03, **ag),
  ell("loin", [-0.04, 0.37, 0], [0.11, 0.075, 0.078], "@loin", k=0.035, rot=[0, 0, -2], **ag),
  ell("belly", [0.0, 0.325, 0], [0.09, 0.035, 0.055], "@belly", k=0.03, kc=0.02),
  ell("rump", [-0.14, 0.355, 0], [0.08, 0.075, 0.08], "@rump", k=0.035, rot=[0, 0, -10], **ag),
  ell("callus", [-0.192, 0.318, 0.02], [0.013, 0.02, 0.015], "@callus", k=0.008, kc=0.005, rot=[0, 0, -10], mirror=True,
      seat={"from": [-0.14, 0.31, 0.022], "out": -0.22}),
]
# ---- the head: round, a SHORT muzzle, the bare pink face, close-set eyes under a low brow
S += [
  ell("neck", [0.21, 0.41, 0], [0.06, 0.055, 0.05], H, k=0.03, bone="neck", **ag),
  ell("cranium", [0.268, 0.462, 0], [0.052, 0.048, 0.046], H, k=0.024, bone="head", **ag),
  ell("crown", [0.258, 0.5, 0], [0.045, 0.018, 0.036], H, k=0.02, kc=0.012, rot=[0, 0, -12], bone="head", **ag),
  ell("cheekR", [0.285, 0.44, 0.032], [0.04, 0.042, 0.024], H, k=0.02, kc=0.014, mirror=True, bone="head", **ag),
  ell("face", [0.302, 0.455, 0], [0.028, 0.034, 0.034], FC, k=0.016, kc=0.008, bone="head"),
  cone("brow", [0.323, 0.474, 0.02], [0.323, 0.474, -0.02], 0.009, 0.009, FC, k=0.007, kc=0.005, bone="head"),
  ell("browH", [0.3, 0.488, 0], [0.032, 0.016, 0.036], H, k=0.012, kc=0.006, bone="head", **ag),
  ell("muzzle", [0.33, 0.428, 0], [0.032, 0.025, 0.025], FC, k=0.014, kc=0.007, bone="head"),
  ell("snoutTop", [0.335, 0.445, 0], [0.025, 0.013, 0.017], FC, k=0.01, kc=0.006, rot=[0, 0, -22], bone="head"),
  sph("snout", [0.352, 0.43, 0], 0.016, FC, k=0.008, kc=0.004, bone="head"),
  ell("nose", [0.364, 0.437, 0], [0.006, 0.01, 0.011], "@nose", k=0.004, kc=0.003, bone="head"),
  ell("nostril", [0.369, 0.433, 0.0048], [0.003, 0.0045, 0.0032], "@nostril", k=0.0015, kc=0.001, rot=[0, 0, -25], mirror=True, bone="head"),
  ell("lip", [0.355, 0.413, 0], [0.016, 0.008, 0.017], "@lip", k=0.006, kc=0.003, bone="head"),
  ell("jaw", [0.322, 0.408, 0], [0.032, 0.016, 0.024], FC, k=0.01, kc=0.006, bone="head"),
  ell("mouth", [0.356, 0.42, 0], [0.012, 0.0022, 0.016], "@nostril", kc=0.0015, op="paint", bone="head"),
  ell("beard", [0.315, 0.395, 0], [0.025, 0.014, 0.028], H, k=0.01, kc=0.008, bone="head", **ag),
  ear("ear", [0.262, 0.468, 0.042], [-0.15, 0.3, 1], [-0.25, 1, 0], 0.022, 0.015, "@ear", "@earIn", cup=0.45, tip=0.7),
]
def shift(s_):
    for k in ("c", "a", "b"):
        if k in s_: s_[k] = [s_[k][0], s_[k][1] + DY, s_[k][2]]
    if "seat" in s_: s_["seat"]["from"] = [s_["seat"]["from"][0], s_["seat"]["from"][1] + DY, s_["seat"]["from"][2]]
    if s_["type"] == "fin":
        s_["root"] = [[q[0], q[1] + DY, q[2]] for q in s_["root"]]; s_["edge"] = [[q[0], q[1] + DY, q[2]] for q in s_["edge"]]
for s_ in S: shift(s_)
S += monkey_limbs(F, 0.66, thick=1.15)
# ---- the tail: SHORT, a quarter of the body, drooping in a curve
P = RIG["tail"]["path"]
S += [cone("tailRoot", [-0.21, 0.36 + DY, 0], [P[0][0] + 0.005, P[0][1], 0], 0.025, 0.019, H, k=0.01, kc=0.006, bone="tail", **ag)]
S += [sweep_tail(P, lambda g: 0.018 - 0.008 * g, "@tail", n=14, pat="agouti", thin=3)]

cols = {"body": "#7e7260", "loin": "#9a7e52", "rump": "#a8824a", "belly": "#b0a48a", "face": "#d89888", "lip": "#c88478", "nose": "#b87870",
        "nostril": "#2a1614", "callus": "#d07a74", "ear": "#c8968a", "earIn": "#d8a89a", "hand": "#5a4a42", "tail": "#8a7656",
        "eye": "#6a4a22", "lid": "#e0a898", "leg": "#7e7260", "foot": "#5a4a42"}
eyes = {"at": [0.326, 0.461 + DY, 0.0155], "from": [0.28, 0.461 + DY, 0.009], "r": 0.0062, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.7, "socket": 1.2}
about = ("THE MACAQUE (2026-11-21, code/tools/creaturegen/rework/bigmam/macaque.py, written whole on its own rig in its standing pose): a "
         "rhesus macaque male, ~0.5 m long, the tail ~0.2 m. Stocky and compact on shorter limbs than a baboon's, walking on palms "
         "and soles; a round head with a SHORT muzzle, the BARE PINK FACE flat round close-set eyes under a low brow, pink lids, small "
         "rounded ears close to the skull, the crown hair brushed back; grey-brown agouti fur turning golden-orange over the loins "
         "and rump, pink callosities, a SHORT drooping tail. Coats: rhesus, the JAPANESE macaque (snow monkey: thick silver-grey "
         "fur, a deep red face), the barbary-like pale brown.")
coats = [{"name": "rhesus"},
         {"name": "japanese", "scale": 1.1, "body": "#8e8a84", "loin": "#8a8680", "rump": "#86827c", "belly": "#a8a49c", "tail": "#86827c",
          "leg": "#8e8a84", "face": "#d0645a", "lip": "#c05a52", "nose": "#b8564e", "lid": "#d0645a", "callus": "#c85a52", "ear": "#b87068", "earIn": "#c88078"},
         {"name": "pale brown", "body": "#9a8a6e", "loin": "#a08e6e", "rump": "#a08e6e", "belly": "#c0b49a", "tail": "#9a8a6e", "leg": "#9a8a6e",
          "face": "#c89a8a", "lid": "#c8a090"}]
build(N, RIG, about, cols, S, eyes=eyes, extra={"coats": coats},
      mesh={"cell": 0.0045, "tris": [7000, 2300], "focus": {"head": 5, "footFL": 3, "footFR": 3, "footHL": 3, "footHR": 3}})
