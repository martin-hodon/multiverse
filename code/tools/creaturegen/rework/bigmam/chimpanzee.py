# THE CHIMPANZEE (2026-11-21, rework/bigmam): a common chimpanzee male, written whole on its own rig in its standing
# pose (bigB_lib.build, the sc/prim/gen way). What makes it a chimp and not a small gorilla: a LEAN body -- no barrel
# chest or hump, the back sloping evenly from the shoulders to a rump not much lower; arms long (knuckle-walking, the
# fingers curled under) but the legs longer than a gorilla's; a smaller head with a FLAT crown (no crest), a jutting
# brow bar, a long PROTRUDING muzzle with a big mobile upper lip, a small flat nose high on it; the BIG round ears
# standing out from the sides of the head; the face BARE and light (pinkish tan round the eyes and mouth), the hair black,
# a little longer on the arms and the cheeks (side-whiskers framing the face), and a pale chin tuft.
import math
from bigB_lib import *

N = "chimpanzee"
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 20, "graze": 0.25, "shy": 6, "print": "paw",
    "rear": [-0.12, 0.5, 0, 0.16, 0.13, 0.13], "front": [0.12, 0.63, 0, 0.18, 0.16, 0.16],
    "neck": [0.24, 0.68, 0, 0.32, 0.7, 0, 0.08, 0.07],
    "head": [0.38, 0.72, 0, 0.08],
    "muzzle": [0.41, 0.68, 0, 0.5, 0.665, 0, 0.055, 0.042], "nose": [0.5, 0.69, 0, 0.014],
    "eyes": [0.455, 0.728, 0.028, 0.0085],
    "legs": {"front": [0.17, 0.64, 0.15, 0.27], "hind": [-0.17, 0.48, 0.1, 0.21], "radii": [0.065, 0.05, 0.04],
             "foot": [0.08, 0.07, 0.05], "kneeF": -1, "kneeH": 1, "bend": [1.01, 1.06], "thigh": 1.2, "toe": 0.025},
    "gaits": {"walk": {"offsets": DIAG, "stride": 0.2, "lift": 0.08}, "run": {"stride": 0.32, "lift": 0.13}},
}
F = frames(N, RIG)
S = []
H, SK, FC = "@body", "@skin", "@face"
shag = {"pat": "shag"}

# ---- the trunk: lean, the back sloping evenly from the shoulders; no hump, no barrel
S += [
  ell("chest", [0.09, 0.6, 0], [0.19, 0.16, 0.15], H, k=0.06, rot=[0, 0, 12], **shag),
  ell("shoulders", [0.16, 0.66, 0], [0.09, 0.07, 0.16], H, k=0.05, **shag),
  ell("belly", [-0.02, 0.52, 0], [0.15, 0.12, 0.125], H, k=0.06, rot=[0, 0, 6], **shag),
  ell("loin", [-0.08, 0.57, 0], [0.13, 0.09, 0.115], H, k=0.05, rot=[0, 0, 10], **shag),
  ell("rump", [-0.17, 0.5, 0], [0.1, 0.105, 0.115], H, k=0.05, rot=[0, 0, 20], **shag),
  ell("chestSkin", [0.21, 0.56, 0], [0.04, 0.09, 0.09], "@chest", k=0.03, kc=0.03, rot=[0, 0, -18]),
]
# ---- the head: flat crown, brow bar, protruding muzzle and lips, small flat nose, big ears
S += [
  ell("neck", [0.3, 0.69, 0], [0.09, 0.085, 0.09], H, k=0.045, bone="neck", **shag),
  ell("cranium", [0.37, 0.74, 0], [0.08, 0.072, 0.07], H, k=0.035, bone="head", **shag),
  ell("crown", [0.355, 0.785, 0], [0.07, 0.03, 0.058], H, k=0.03, bone="head", **shag),
  ell("cheek", [0.4, 0.705, 0.05], [0.05, 0.055, 0.032], H, k=0.025, kc=0.015, mirror=True, bone="head", **shag),
  # the bare face: a light heart round the eyes, the brow bar over it
  ell("face", [0.43, 0.725, 0], [0.036, 0.036, 0.048], FC, k=0.02, kc=0.012, bone="head"),
  cone("brow", [0.452, 0.757, 0.043], [0.452, 0.757, -0.043], 0.018, 0.018, FC, k=0.012, kc=0.008, bone="head"),
  sph("browC", [0.458, 0.757, 0], 0.016, FC, k=0.01, kc=0.006, bone="head"),
  ell("mask", [0.445, 0.727, 0.026], [0.018, 0.016, 0.02], "@mask", kc=0.008, op="paint", mirror=True, bone="head"),
  ell("forehead", [0.415, 0.775, 0], [0.04, 0.022, 0.05], H, k=0.018, kc=0.01, bone="head", **shag),
  # the MUZZLE: long, jutting, rounded; the upper lip deep and convex, the chin receding under the lower lip
  ell("muzzle", [0.472, 0.672, 0], [0.046, 0.037, 0.035], FC, k=0.022, kc=0.01, bone="head"),
  ell("snoutTop", [0.468, 0.703, 0], [0.034, 0.016, 0.025], FC, k=0.015, kc=0.008, rot=[0, 0, -18], bone="head"),
  ell("lipU", [0.506, 0.668, 0], [0.021, 0.026, 0.03], "@lip", k=0.014, kc=0.006, bone="head"),
  ell("lipL", [0.496, 0.636, 0], [0.023, 0.015, 0.027], "@lip", k=0.012, kc=0.006, bone="head"),
  ell("chin", [0.466, 0.627, 0], [0.028, 0.017, 0.03], FC, k=0.012, kc=0.006, bone="head"),
  ell("mouth", [0.513, 0.649, 0], [0.012, 0.0028, 0.03], "@nostril", k=0.002, kc=0.0015, op="sub", bone="head"),
  ell("mouthP", [0.51, 0.649, 0], [0.015, 0.0045, 0.03], "@mouthC", kc=0.003, op="paint", bone="head"),
  ell("mouthS", [0.496, 0.648, 0.024], [0.016, 0.0045, 0.008], "@mouthC", kc=0.003, rot=[0, 40, 0], op="paint", mirror=True, bone="head"),
  ell("nose", [0.493, 0.701, 0], [0.012, 0.014, 0.02], "@nose", k=0.007, kc=0.004, bone="head"),
  ell("nostril", [0.502, 0.695, 0.008], [0.004, 0.0065, 0.0055], "@nostril", k=0.0015, kc=0.001, mirror=True, bone="head"),
  ell("chinTuft", [0.475, 0.605, 0], [0.018, 0.016, 0.022], "@tuft", k=0.01, kc=0.008, bone="head", **shag),
  # side-whiskers: the black hair framing the face, from the temples down past the jaw
  ell("whisk", [0.425, 0.68, 0.052], [0.028, 0.045, 0.02], H, k=0.016, kc=0.012, rot=[0, 0, -12], mirror=True, bone="head", **shag),
  # the BIG round ears, standing out from the sides of the head behind the eyes
  ear("ear", [0.375, 0.73, 0.062], [0.05, 0.05, 1], [0.15, 1, 0], 0.056, 0.04, "@earC", "@earIn", cup=0.5, tip=0.75),
]
# ---- the arms: long, black, the hair longer on the forearm
sh, el, wr = F.J("legFLu"), F.J("legFLl"), F.end("legFLl")
S += [
  tube("arm", [add(sh, [0, 0.02, -0.01]) + [0.07], lerp(sh, el, 0.5) + [0.058], el + [0.05]], H, k=0.03, bone="legFLu", mirror=True, **shag),
  cone("forearm", el, add(wr, [0.004, 0.015, 0]), 0.052, 0.036, H, k=0.025, bone="legFLl", mirror=True, **shag),
  ell("delt", add(sh, [0.0, 0.0, 0.005]), [0.075, 0.085, 0.06], H, k=0.03, mirror=True, **shag),
]
# ---- the hands: KNUCKLE-WALKING -- a long narrow hand, the fingers curled under, the backs of their middle joints down
x0, z0 = wr[0], wr[2]
S += [ell("handB", [x0 + 0.03, 0.07, z0], [0.055, 0.035, 0.045], H, k=0.02, bone="footFL", mirror=True)]
for j in range(4):
    z = z0 + (j - 1.5) * 0.023 + 0.005
    xk = x0 + 0.075 - abs(j - 1.6) * 0.007
    S += [
      cone(f"fing{j}a", [xk - 0.035, 0.06, z], [xk, 0.026, z], 0.012, 0.011, SK, k=0.004, kc=0.002, bone="footFL", mirror=True),
      cone(f"fing{j}b", [xk + 0.001, 0.018, z], [xk - 0.028, 0.015, z], 0.011, 0.0095, "@pad", k=0.003, kc=0.002, bone="footFL", mirror=True),
      sph(f"knk{j}", [xk + 0.002, 0.024, z], 0.012, "@pad", k=0.003, kc=0.0015, bone="footFL", mirror=True),
    ]
S += [cone("thumb", [x0 + 0.01, 0.055, z0 - 0.036], [x0 + 0.04, 0.025, z0 - 0.045], 0.012, 0.0095, SK, k=0.004, kc=0.002, bone="footFL", mirror=True)]
# ---- the legs: longer than a gorilla's, bent; an ape's foot, the great toe apart
hp, kn, an = F.J("legHLu"), F.J("legHLl"), F.end("legHLl")
d = [kn[0] - hp[0], kn[1] - hp[1]]; th = math.degrees(math.atan2(d[0], -d[1]))
S += [
  ell("thigh", lerp(hp, kn, 0.45), [0.07, 0.12, 0.07], H, k=0.035, rot=[0, 0, th], bone="legHLu", mirror=True, **shag),
  cone("shank", kn, add(an, [0.005, 0.01, 0]), 0.05, 0.038, H, k=0.022, bone="legHLl", mirror=True, **shag),
]
fx, fz = an[0], an[2]
S += [
  ell("heel", [fx - 0.015, 0.035, fz], [0.035, 0.033, 0.032], SK, k=0.012, kc=0.006, bone="footHL", mirror=True),
  ell("sole", [fx + 0.035, 0.026, fz + 0.004], [0.07, 0.024, 0.038], SK, k=0.012, kc=0.006, bone="footHL", mirror=True),
  ell("instep", [fx + 0.02, 0.048, fz], [0.05, 0.026, 0.035], H, k=0.015, kc=0.012, bone="footHL", mirror=True),
  # (2026-12-19 motion review: the great toe's tip was 7 mm off the midline -- the mirrored mesh joined the two across
  #  it, a rod of skin stretched between the hind feet as they parted in the stride; now angled in less, its tip 2 cm off)
  cone("hallux", [fx + 0.03, 0.022, fz - 0.028], [fx + 0.075, 0.015, fz - 0.04], 0.012, 0.01, SK, k=0.004, kc=0.002, bone="footHL", mirror=True),
]
for j in range(4):
    z = fz - 0.012 + j * 0.015
    S += [cone(f"toe{j}", [fx + 0.085, 0.018, z], [fx + 0.13 - j * 0.005, 0.01, z + 0.003], 0.0095, 0.0078, SK, k=0.003, kc=0.0015, bone="footHL", mirror=True)]

cols = {"body": "#1e1c1b", "skin": "#3a302b", "face": "#8a7062", "chest": "#4a3c34", "lip": "#7a5e52", "nose": "#5e463c", "mask": "#6a5448",
        "nostril": "#1a1210", "mouthC": "#4a3028", "earC": "#7a6052", "earIn": "#8e7062", "tuft": "#6a6460", "pad": "#3e3430", "eye": "#4a2c14",
        "lid": "#6a5040", "leg": "#1e1c1b", "foot": "#2a2422", "tail": "#1e1c1b"}
eyes = {"at": [0.458, 0.727, 0.027], "from": [0.4, 0.727, 0.017], "r": 0.0085, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.62, "socket": 1.2}
about = ("THE CHIMPANZEE (2026-11-21, code/tools/creaturegen/rework/bigmam/chimpanzee.py, written whole on its own rig in its standing "
         "pose): a common chimpanzee male, ~0.8 m at the shoulder on all fours. Lean -- the back sloping evenly from the shoulders, "
         "no gorilla's hump or barrel; long black-haired arms, KNUCKLE-WALKING on fingers curled under; longer legs than a gorilla's, an "
         "ape's foot with the great toe apart. A smaller head with a flat crown, a jutting brow bar, the long PROTRUDING muzzle with a "
         "deep mobile upper lip and a small flat nose; BIG round ears standing out; the face BARE and light, side-whiskers framing it, "
         "a pale chin tuft. Coats: the adult (pinkish-grey-brown face), the young (pale face, white chin tuft), an old male's darkened face, the dark-faced.")
coats = [{"name": "adult"},
         {"name": "young", "scale": 0.8, "face": "#c09a84", "lip": "#b08a76", "nose": "#8a6a5a", "mask": "#a07e6a", "earC": "#a8806e", "earIn": "#b89280", "tuft": "#e8e4dc"},
         {"name": "old male", "scale": 1.05, "face": "#6e5446", "lip": "#64483c", "nose": "#4a362c", "earC": "#5e4a40", "earIn": "#6e5446", "lid": "#4a3a30"},
         {"name": "dark-faced", "scale": 0.95, "face": "#3a2e2a", "lip": "#4e3a34", "nose": "#2a201c", "earC": "#3a2e2a", "earIn": "#4a3a34", "lid": "#2a2220", "tuft": "#2a2624"}]
# the head BIGGER (a chimp's head is large for its body): every head shape grown 1.12x about the neck's top
HP, HS = [0.32, 0.7, 0], 1.12
def lift(p): return [HP[i] + HS * (p[i] - HP[i]) for i in range(3)]
for s_ in S:
    if s_.get("bone") != "head": continue
    for k in ("c", "a", "b"):
        if k in s_: s_[k] = lift(s_[k])
    for k in ("r", "ra", "rb", "k", "kc"):
        if k in s_: s_[k] = [v * HS for v in s_[k]] if isinstance(s_[k], list) else s_[k] * HS
    if s_["type"] == "fin":
        s_["root"] = [lift(q) for q in s_["root"]]; s_["edge"] = [lift(q) for q in s_["edge"]]
        s_["thick"] *= HS; s_["innerRim"] *= HS; s_["fair"]["r"] *= HS
eyes = {**eyes, "at": lift(eyes["at"]), "from": lift(eyes["from"]), "r": eyes["r"] * HS}
build(N, RIG, about, cols, S, eyes=eyes, extra={"coats": coats},
      mesh={"tris": [9000, 3000], "cell": 0.005, "focus": {"head": 5, "footFL": 3, "footFR": 3, "footHL": 2.5, "footHR": 2.5}})
