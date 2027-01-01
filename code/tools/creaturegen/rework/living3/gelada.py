# THE GELADA (Theropithecus gelada; 2026-12-21, rework/living3/gelada.py): written whole on its own rig in its standing pose
# with mammalsA/aprim.py (imported) at the macaque's size (bigmam/macaque.py's rig, its plan), then scaled K. What makes it
# a gelada and not a baboon: the male's long brown CAPE (MANE) of hair over the neck, shoulders and back to the middle of
# the trunk, a crest on the crown and swept-back cheek whiskers; the BARE RED HOURGLASS patch on the chest and throat (the
# "bleeding heart"); a dark face with a rounded muzzle -- shorter than a baboon's -- the nostrils set back on its top, turned
# UP; pale upper eyelids flashed under the heavy brow; a long tail with a dark TUFT. Brown, the cape paler and longer, the
# hands and feet dark. Female (variant): smaller, no cape, a ring of pale beads round her chest patch. Ethiopian highlands.
import math, sys, os, json, random
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mammalsA"))
from aprim import *                                   # noqa: F401,F403
sys.path.insert(0, os.path.join(CG, "dozen")); import dlib
sys.path.insert(0, HERE); from l3lib import index, check, face
from primlib import hanging_locks, lock, strands
from coatlib import lying_locks

N = "gelada"
K = 1.35         # the macaque's size x K (~0.7 m head and body, the tail ~0.45 m, a male 18-20 kg)
DY = -0.04
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 26, "graze": 0.6, "shy": 6, "print": "paw",
    "rear": [-0.12, 0.35 + DY, 0, 0.13, 0.1, 0.1], "front": [0.08, 0.37 + DY, 0, 0.14, 0.11, 0.1],
    "neck": [0.18, 0.4 + DY, 0, 0.24, 0.43 + DY, 0, 0.055, 0.05],
    "head": [0.27, 0.45 + DY, 0, 0.055],
    "muzzle": [0.29, 0.43 + DY, 0, 0.36, 0.415 + DY, 0, 0.034, 0.026], "nose": [0.365, 0.425 + DY, 0, 0.008],
    "eyes": [0.318, 0.46 + DY, 0.016, 0.006],
    "legs": {"front": [0.12, 0.34 + DY, 0.07, 0.15], "hind": [-0.15, 0.33 + DY, 0.065, 0.14], "radii": [0.034, 0.026, 0.019],
             "foot": [0.035, 0.02, 0.02], "kneeF": -1, "kneeH": 1, "bend": [1.02, 1.06], "toe": 0.02},
    "tail": {"path": [[-0.24, 0.37 + DY], [-0.31, 0.38 + DY], [-0.37, 0.33 + DY], [-0.4, 0.24 + DY], [-0.41, 0.15 + DY], [-0.405, 0.07 + DY]],
             "r1": 0.017, "r2": 0.011, "sway": 9, "speed": 0.6},
    "gaits": {"walk": {"offsets": DIAG}},
    "params": {"male": True, "female": False},
}
open(MAM + N + ".json", "w").write(dumps({"name": N, "_about": "(rig)", **RIG, "c": {"body": "#806040"}}))
index("creatures/mammals/" + N, "creatures/mammals/")   # (t_frames reads only indexed species)
F = frames(N, RIG)
S = []
H, FC = "@body", "@face"
ag = {"pat": "agouti"}
y0 = DY
# ---- the trunk: a baboon's but deeper in the chest; the RED HOURGLASS on the chest and throat
S += [
  ell("chest", [0.07, 0.37 + y0, 0], [0.125, 0.105, 0.09], H, k=0.035, rot=[0, 0, 8], **ag),
  ell("shoulder", [0.12, 0.41 + y0, 0], [0.075, 0.055, 0.09], H, k=0.03, **ag),
  ell("loin", [-0.04, 0.37 + y0, 0], [0.11, 0.075, 0.078], H, k=0.035, rot=[0, 0, -2], **ag),
  ell("belly", [0.0, 0.325 + y0, 0], [0.09, 0.035, 0.055], "@belly", k=0.03, kc=0.02),
  ell("rump", [-0.14, 0.355 + y0, 0], [0.08, 0.075, 0.08], H, k=0.035, rot=[0, 0, -10], **ag),
  ell("callus", [-0.192, 0.318 + y0, 0.02], [0.013, 0.02, 0.015], "@callus", k=0.008, kc=0.005, rot=[0, 0, -10], mirror=True,
      seat={"from": [-0.14, 0.31 + y0, 0.022], "out": -0.22}),
  # the hourglass: two lobes, the upper on the throat-chest, the lower on the breast, a narrow waist between
  ell("heartU", [0.2, 0.345 + y0, 0], [0.05, 0.034, 0.036], "@heart", kc=0.004, rot=[0, 0, 40], op="paint"),
  ell("heartL", [0.175, 0.29 + y0, 0], [0.05, 0.03, 0.04], "@heart", kc=0.004, rot=[0, 0, 40], op="paint"),
  ell("heartW", [0.19, 0.318 + y0, 0], [0.03, 0.012, 0.016], "@heart", kc=0.003, rot=[0, 0, 40], op="paint"),
]
# the female's ring of pale beads round her patch
for j in range(16):
    a = 2 * math.pi * j / 16
    S += [ell(f"bead{j}", [0.19, 0.318 + y0 + 0.062 * math.sin(a), 0.044 * math.cos(a) * (0.75 + 0.25 * abs(math.sin(a)))], [0.05, 0.0055, 0.0055],
              "@bead", kc=0.002, op="paint", when="female")]
# ---- the head: the dark face, rounded muzzle with UPTURNED nostrils on its top, heavy brow, pale lids, swept cheek whiskers
S += [
  ell("neck", [0.21, 0.41 + y0, 0], [0.06, 0.055, 0.05], H, k=0.03, bone="neck", **ag),
  ell("cranium", [0.268, 0.462 + y0, 0], [0.052, 0.05, 0.046], H, k=0.024, bone="head", **ag),
  ell("cheekR", [0.27, 0.44 + y0, 0.036], [0.05, 0.045, 0.028], "@whisk", k=0.02, kc=0.014, rot=[0, 0, -12], mirror=True, bone="head", hair=0.8),
  ell("face", [0.306, 0.456 + y0, 0], [0.03, 0.038, 0.035], FC, k=0.016, kc=0.008, bone="head"),
  cone("brow", [0.322, 0.476 + y0, 0.021], [0.322, 0.476 + y0, -0.021], 0.0105, 0.0105, FC, k=0.007, kc=0.005, bone="head"),
  ell("browH", [0.298, 0.49 + y0, 0], [0.034, 0.016, 0.036], H, k=0.012, kc=0.006, bone="head", **ag),
  ell("eyeDk", [0.318, 0.464 + y0, 0.012], [0.022, 0.018, 0.02], FC, kc=0.006, op="paint", mirror=True, bone="head"),
  ell("lidL", [0.328, 0.466 + y0, 0.0155], [0.004, 0.006, 0.008], "@lidP", kc=0.0025, op="paint", mirror=True, bone="head"),
  cone("muzzle", [0.315, 0.437 + y0, 0], [0.362, 0.424 + y0, 0], 0.03, 0.018, FC, k=0.012, kc=0.006, bone="head"),
  ell("snoutTop", [0.335, 0.448 + y0, 0], [0.028, 0.01, 0.016], FC, k=0.01, kc=0.006, rot=[0, 0, -14], bone="head"),
  sph("snout", [0.362, 0.425 + y0, 0], 0.0165, FC, k=0.008, kc=0.004, bone="head"),
  ell("nose", [0.36, 0.44 + y0, 0], [0.01, 0.0045, 0.011], "@nose", k=0.004, kc=0.003, bone="head"),
  ell("nostril", [0.364, 0.4425 + y0, 0.005], [0.0045, 0.002, 0.003], "@nostril", k=0.0012, kc=0.001, mirror=True, bone="head"),
  ell("lip", [0.36, 0.41 + y0, 0], [0.016, 0.007, 0.016], FC, k=0.006, kc=0.003, bone="head"),
  ell("jaw", [0.325, 0.41 + y0, 0], [0.032, 0.015, 0.024], FC, k=0.01, kc=0.006, bone="head"),
  ell("mouth", [0.364, 0.417 + y0, 0], [0.016, 0.0022, 0.018], "@nostril", kc=0.0015, op="paint", bone="head"),
  ell("throatR", [0.25, 0.39 + y0, 0], [0.03, 0.02, 0.03], "@heart", kc=0.006, op="paint", bone="head"),
  ear("ear", [0.262, 0.47 + y0, 0.043], [-0.15, 0.3, 1], [-0.25, 1, 0], 0.016, 0.012, "@body", "@body", cup=0.45, tip=0.7),
]
S += monkey_limbs(F, 0.7, thick=1.15)
# ---- the TAIL: long, hanging in a curve, a dark TUFT at its end
P = RIG["tail"]["path"]
S += [cone("tailRoot", [-0.21, 0.36 + y0, 0], [P[0][0] + 0.005, P[0][1], 0], 0.024, 0.018, H, k=0.01, kc=0.006, bone="tail", **ag)]
S += [sweep_tail(P, lambda g: 0.016 - 0.007 * g + 0.012 * max(0.0, (g - 0.72) / 0.28) ** 0.7 * (1 - max(0.0, (g - 0.94) / 0.06)), "@tail", n=30,
                 pat="agouti", bands=[[0.0, 0.7, "@tail"], [0.76, 1.0, "@tuft"]], bandEdge=0.03, end="round", hair=0.7)]
# ---- the male's CAPE: long locks from the crown's back over the neck, the shoulders and down the back to mid-trunk,
#      hanging down the shoulders and flanks; several overlapping rows, longest over the shoulders
rng = random.Random(11)
def sect(x):   # the trunk's cross-section there (standing pose): top y, half-height, half-width
    if x > 0.17: return 0.43 + y0 + (x - 0.17) * 0.5, 0.055, 0.058
    if x > 0.0: return 0.462 + y0, 0.09, 0.094
    return 0.462 + y0 + x * 0.35, 0.085, 0.082
def env(x):    # the lock length: longest over the shoulders, short toward the mid-back and up the neck
    if x > 0.12: return 0.17 - (x - 0.12) * 0.9
    return 0.09 + 0.08 * max(0.0, (x + 0.07) / 0.19)
S += strands(lying_locks("cape", rng, sect, 0.25, -0.07, ((0.12, 0.004, 1.0), (0.4, 0.007, 0.95), (0.7, 0.01, 0.88), (1.0, 0.013, 0.78), (1.25, 0.016, 0.66)),
                 env, ["@cape", "@capeT", "@cape"], bone=lambda x: "neck" if x > 0.19 else "body", n=30, r0=0.0095, when="male", pat="agouti"),
             n=7, sides=4, far_every=3)   # (strands: 300 lock horns were 150k of its 163k near triangles)

cols = {"body": "#76583a", "belly": "#9a8064", "cape": "#806242", "capeT": "#9a7a52", "whisk": "#a08058", "face": "#2a1e1a", "nose": "#3a2a24",
        "nostril": "#0c0806", "heart": "#c8283a", "bead": "#e8d8c8", "lidP": "#d8c4b0", "callus": "#3a2a24", "hand": "#2a201a",
        "tail": "#6e5236", "tuft": "#2e2218", "eye": "#5a3a1a", "lid": "#2a1e1a", "leg": "#5e4430", "foot": "#2a201a"}
eyes = {"at": [0.327, 0.458 + y0, 0.0155], "from": [0.28, 0.458 + y0, 0.009], "r": 0.0062, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.74, "socket": 1.2}
about = ("THE GELADA (Theropithecus gelada; 2026-12-21, code/tools/creaturegen/rework/living3/gelada.py, written whole on its own rig in "
         "its standing pose with mammalsA/aprim.py at the macaque's size, then scaled 1.35): a male ~0.7 m head and body, the tail "
         "~0.45 m. A grass-eating baboon of the Ethiopian highlands: the male's long brown CAPE of hair over the neck, shoulders and "
         "back, a crest on the crown, swept-back cheek whiskers; the BARE RED HOURGLASS on the chest and throat; a dark face, the "
         "rounded muzzle shorter than a baboon's with the nostrils set back on its top, turned up; pale upper lids under a heavy "
         "brow; a long tail with a dark tuft; dark hands and feet. Coats: brown, pale. Variant `female`: .75 the size, no cape, "
         "a ring of pale beads round her chest patch.")
coats = [{"name": "brown"}, {"name": "brown"}, {"name": "pale", "body": "#8e7050", "cape": "#b89a6e", "whisk": "#b0926a", "tail": "#86684a"}]
variants = {"female": {"params": {"male": False, "female": True}, "scale": 0.75,
                       "colors": {"body": "#7e6042", "heart": "#b8404a", "whisk": "#8a6c4c"}}}
build(N, RIG, about, cols, S, eyes=eyes, extra={"coats": coats, "variants": variants},
      mesh={"cell": 0.0045, "tris": [8000, 2400], "focus": {"head": 5, "footFL": 3, "footFR": 3, "footHL": 3, "footHR": 3}})
d = read(MAM + N + ".json")
dlib.scale_def(d, K)
d["tail"]["path"] = [[round(x * K, 4), round(y * K, 4)] for x, y in d["tail"]["path"]]
d["sculpt"]["mesh"]["cell"] = round(0.0045 * K, 4)
open(MAM + N + ".json", "w").write(dumps(d))
check("creatures/mammals/" + N)
if "--shot" in sys.argv:
    face("creatures/mammals/" + N, N, 0.42, 0.56, 0.4, views="side,q", look=(1.5, 0.3, 1.2))
