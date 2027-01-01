# THE GUENON (2026-11-21, rework/bigmam): a vervet monkey male (Chlorocebus), written whole on its own rig in its
# standing pose (bigB_lib.build; the limbs baboon.py's at .6, thinned). What makes it a guenon: a SLIM, light body on
# long slender limbs, the back level; a small ROUND head with a short muzzle, the BLACK bare face framed by a WHITE BROW
# BAND across the forehead and white cheek whiskers swept back; small ears; olive-grey agouti back, the belly and inner
# limbs white, the hands and feet black; and a LONG tail -- longer than head and body -- carried up off the rump in an
# arch and hanging behind, black-tipped.
import math
from bigB_lib import *

N = "guenon"
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 26, "graze": 0.35, "shy": 8, "print": "paw",
    "rear": [-0.11, 0.37, 0, 0.12, 0.075, 0.07], "front": [0.08, 0.38, 0, 0.12, 0.08, 0.07],
    "neck": [0.17, 0.41, 0, 0.23, 0.44, 0, 0.045, 0.04],
    "head": [0.26, 0.46, 0, 0.045],
    "muzzle": [0.28, 0.445, 0, 0.325, 0.435, 0, 0.026, 0.02], "nose": [0.33, 0.443, 0, 0.006],
    "eyes": [0.3, 0.47, 0.013, 0.005],
    "legs": {"front": [0.12, 0.36, 0.058, 0.17], "hind": [-0.15, 0.35, 0.055, 0.165], "radii": [0.027, 0.02, 0.015],
             "foot": [0.03, 0.017, 0.017], "kneeF": -1, "kneeH": 1, "bend": [1.02, 1.07], "toe": 0.02},
    "tail": {"path": [[-0.215, 0.38], [-0.3, 0.47], [-0.42, 0.52], [-0.55, 0.47], [-0.64, 0.35], [-0.68, 0.2]], "r1": 0.013, "r2": 0.008, "sway": 8, "speed": 0.5},
    "gaits": {"walk": {"offsets": DIAG}},
}
F = frames(N, RIG)
S = []
H, FC = "@body", "@face"
ag = {"pat": "agouti"}

# ---- the trunk: slim, the back level, white beneath
S += [
  ell("chest", [0.07, 0.385, 0], [0.11, 0.08, 0.068], H, k=0.03, rot=[0, 0, 6], **ag),
  ell("shoulder", [0.11, 0.415, 0], [0.06, 0.04, 0.07], H, k=0.025, **ag),
  ell("loin", [-0.04, 0.385, 0], [0.1, 0.06, 0.062], H, k=0.03, **ag),
  ell("belly", [0.0, 0.345, 0], [0.11, 0.03, 0.048], "@belly", k=0.025, kc=0.02),
  ell("throatW", [0.19, 0.39, 0], [0.03, 0.028, 0.02], "@belly", kc=0.02, op="paint"),
  ell("rump", [-0.13, 0.375, 0], [0.07, 0.062, 0.066], H, k=0.03, rot=[0, 0, -10], **ag),
]
# ---- the head: small and round, the black face, the white brow band and cheek whiskers
S += [
  ell("neck", [0.2, 0.42, 0], [0.05, 0.045, 0.04], H, k=0.025, bone="neck", **ag),
  ell("cranium", [0.255, 0.47, 0], [0.044, 0.042, 0.04], H, k=0.02, bone="head", **ag),
  ell("crown", [0.245, 0.497, 0], [0.036, 0.012, 0.03], H, k=0.016, kc=0.01, rot=[0, 0, -10], bone="head", **ag),
  # the cheek whiskers: white tufts swept back from beside the face
  ell("whisk", [0.27, 0.452, 0.03], [0.02, 0.022, 0.009], "@white", k=0.012, kc=0.008, rot=[0, -25, -10], mirror=True, bone="head", hair=0.8),
  ell("whiskTip", [0.256, 0.449, 0.035], [0.013, 0.015, 0.007], "@white", k=0.008, kc=0.006, rot=[0, -35, 0], mirror=True, bone="head", hair=0.8),
  ell("face", [0.29, 0.463, 0], [0.024, 0.03, 0.027], FC, k=0.012, kc=0.006, bone="head"),
  cone("brow", [0.303, 0.481, 0.016], [0.303, 0.481, -0.016], 0.0075, 0.0075, FC, k=0.006, kc=0.004, bone="head"),
  # the WHITE BROW BAND: a bar of white hair across the forehead, over the brow ridge
  ell("browBand", [0.294, 0.492, 0], [0.012, 0.0085, 0.032], "@brow", k=0.008, kc=0.004, rot=[0, 0, -15], bone="head", hair=0.6),
  ell("muzzle", [0.31, 0.44, 0], [0.026, 0.02, 0.02], FC, k=0.011, kc=0.006, bone="head"),
  ell("snoutTop", [0.312, 0.453, 0], [0.019, 0.01, 0.014], FC, k=0.008, kc=0.005, rot=[0, 0, -20], bone="head"),
  sph("snout", [0.325, 0.441, 0], 0.012, FC, k=0.006, kc=0.003, bone="head"),
  ell("nostril", [0.336, 0.444, 0.0038], [0.0025, 0.0035, 0.0025], "@nostril", k=0.001, kc=0.001, rot=[0, 0, -25], mirror=True, bone="head"),
  ell("lip", [0.327, 0.428, 0], [0.012, 0.006, 0.013], FC, k=0.005, kc=0.003, bone="head"),
  ell("jaw", [0.302, 0.425, 0], [0.025, 0.013, 0.019], FC, k=0.008, kc=0.005, bone="head"),
  ell("mouth", [0.328, 0.434, 0], [0.01, 0.0018, 0.012], "@nostril", kc=0.001, op="paint", bone="head"),
  ell("chinW", [0.3, 0.42, 0], [0.016, 0.008, 0.016], "@white", k=0.008, kc=0.006, bone="head", hair=0.6),
  ear("ear", [0.247, 0.476, 0.036], [-0.2, 0.35, 1], [-0.25, 1, 0], 0.019, 0.013, "@ear", "@earIn", cup=0.45, tip=0.7),
]
S += monkey_limbs(F, 0.6, HAND="@hand", thick=0.88, fingers=1.1)
# the inner limbs white: paint over the insides of the thighs and arms
for s_ in S:
    if s_["id"] in ("thigh",): s_["color"] = H
# ---- the tail: LONG, arching up off the rump and hanging behind, darker to a black tip
P = RIG["tail"]["path"]
S += [cone("tailRoot", [-0.19, 0.37, 0], [P[0][0] + 0.005, P[0][1] + 0.003, 0], 0.02, 0.014, H, k=0.008, kc=0.005, bone="tail", **ag)]
S += [sweep_tail(P, lambda g: 0.0125 - 0.0065 * g, "@tail", n=36, pat="agouti", thin=3, bands=[[0.82, 1.0, "@tip"]])]

cols = {"body": "#7e7c5e", "belly": "#e4e0d2", "white": "#f0ece2", "brow": "#f4f0e8", "face": "#1e1c1c", "nostril": "#080606", "ear": "#2a2826", "earIn": "#3a3634",
        "hand": "#222020", "tail": "#7a7860", "tip": "#1e1c1a", "eye": "#5a3a1a", "lid": "#2a2624", "leg": "#7e7c5e", "foot": "#222020"}
eyes = {"at": [0.306, 0.471, 0.0125], "from": [0.27, 0.471, 0.007], "r": 0.006, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.7, "socket": 1.2}
about = ("THE GUENON (2026-11-21, code/tools/creaturegen/rework/bigmam/guenon.py, written whole on its own rig in its standing pose): a vervet "
         "monkey male, ~0.5 m long, the tail ~0.65 m. SLIM and light on long slender limbs, walking on palms and soles, the back level; a "
         "small ROUND head, short muzzle, the BLACK bare face framed by a WHITE BROW BAND and white cheek whiskers swept back, a white "
         "chin; olive-grey agouti back, the belly and inner thighs white, hands and feet black; a LONG tail arching up off the rump and "
         "hanging behind, black-tipped. Coats: vervet; DE BRAZZA's (grey, an orange-red crescent over the brow, a white beard); the "
         "grivet (paler, browner olive).")
coats = [{"name": "vervet"},
         {"name": "de brazza", "scale": 1.05, "body": "#6e6c6a", "leg": "#2a2828", "tail": "#2e2c2a", "white": "#f2eee6", "brow": "#c8642a", "belly": "#8a8682",
          "hand": "#1a1818", "foot": "#1a1818"},
         {"name": "grivet", "body": "#8e8460", "tail": "#8a8060", "leg": "#8e8460", "tip": "#5a5440"}]
build(N, RIG, about, cols, S, eyes=eyes, extra={"coats": coats},
      mesh={"cell": 0.004, "tris": [7000, 2300], "focus": {"head": 5, "footFL": 3, "footFR": 3, "footHL": 3, "footHR": 3}})
