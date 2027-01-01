# THE MANDRILL (2026-12-19, rework/mammalsA): Mandrillus sphinx, the adult male, written whole on its own rig in its
# standing pose (aprim.build, the sc/prim/gen way; the limbs the baboon's at 1.05, thickened). What makes it a mandrill
# and not a baboon: a HEAVY, stocky body on stout limbs, no mane cape; a BIG head with a long, deep muzzle whose top is a
# bright RED stripe running to a red nose-pad, and whose sides are swollen into BLUE RIDGED cheek pads (paranasal
# swellings, four long ridges a side); a heavy black brow ridge under a crest of crown hair; a YELLOW-ORANGE BEARD under
# the jaw; dark olive-brown agouti fur, the belly and inner limbs paler grey; a stub of a TAIL held up over the bare,
# BLUE-VIOLET rump with its red-pink callosities. Variant `female`: smaller (.7), the muzzle dark with only a dusky
# blue-grey on the pads and a dull pink nose, the beard pale, no crest.
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aprim import *

N = "mandrill"
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 20, "graze": 0.35, "shy": 5, "print": "paw",
    "rear": [-0.2, 0.465, 0, 0.21, 0.16, 0.16], "front": [0.13, 0.56, 0, 0.23, 0.2, 0.17],
    "neck": [0.3, 0.6, 0, 0.4, 0.645, 0, 0.1, 0.09],
    "head": [0.43, 0.67, 0, 0.08],
    "muzzle": [0.47, 0.65, 0, 0.64, 0.59, 0, 0.06, 0.04], "nose": [0.67, 0.6, 0, 0.016],
    "eyes": [0.5, 0.69, 0.025, 0.01],
    "legs": {"front": [0.2, 0.5, 0.105, 0.24], "hind": [-0.25, 0.445, 0.095, 0.213], "radii": [0.055, 0.042, 0.03],
             "foot": [0.05, 0.03, 0.03], "kneeF": -1, "kneeH": 1, "bend": [1.02, 1.06], "toe": 0.03},
    "tail": {"path": [[-0.34, 0.515], [-0.37, 0.545], [-0.385, 0.575], [-0.39, 0.595]], "r1": 0.022, "r2": 0.015, "sway": 6, "speed": 0.6},
    "gaits": {"walk": {"offsets": DIAG}},
    "params": {"male": True},
}
F = frames(N, RIG)
S = []
H, FC = "@body", "@face"
ag = {"pat": "agouti"}
M = {"when": "male"}

# ---- the trunk: heavy and deep-chested, the back near level, paler beneath
S += [
  ell("chest", [0.12, 0.555, 0], [0.19, 0.16, 0.15], H, k=0.05, rot=[0, 0, 8], **ag),
  ell("shoulder", [0.17, 0.63, 0], [0.14, 0.085, 0.16], H, k=0.05, **ag),
  # the mane over the shoulders and nape: longer, darker hair
  ell("mane", [0.22, 0.675, 0], [0.18, 0.085, 0.165], "@crest", k=0.05, kc=0.03, rot=[0, 0, 12], hair=0.9, **ag),
  ell("loin", [-0.05, 0.525, 0], [0.17, 0.1, 0.112], H, k=0.05, rot=[0, 0, -9], **ag),
  ell("belly", [0.01, 0.47, 0], [0.14, 0.05, 0.085], "@belly", k=0.04, kc=0.03),
  ell("rump", [-0.21, 0.49, 0], [0.115, 0.105, 0.11], H, k=0.05, rot=[0, 0, -8], **ag),
  # the bare rump: blue-violet buttocks either side of the red-pink callosities
  ell("rumpBlue", [-0.32, 0.465, 0.045], [0.04, 0.07, 0.05], "@rumpB", k=0.015, kc=0.008, rot=[0, 0, -10], mirror=True),
  ell("callus", [-0.33, 0.43, 0.03], [0.03, 0.042, 0.03], "@callus", k=0.01, kc=0.006, rot=[0, 0, -10], mirror=True),
  ell("rumpPink", [-0.333, 0.485, 0], [0.02, 0.035, 0.03], "@callus", kc=0.006, op="paint"),
]
# ---- the head: big, the long deep muzzle, red stripe and nose, blue ridged pads, black brow, yellow beard
MZ = -21          # the muzzle's slope (degrees)
ca, sa = math.cos(math.radians(MZ)), math.sin(math.radians(MZ))
def along(t, up=0.0, z=0.0):
    """a point on the muzzle's axis: t metres from (0.49, 0.675) down its slope, `up` square to it"""
    t = t * 0.85
    return [0.5 + t * ca - up * sa, 0.652 + t * sa + up * ca, z]
S += [
  ell("neck", [0.34, 0.62, 0], [0.1, 0.09, 0.09], H, k=0.04, bone="neck", **ag),
  ell("nape", [0.35, 0.68, 0], [0.09, 0.06, 0.085], H, k=0.035, bone="neck", **ag),
  ell("cranium", [0.43, 0.69, 0], [0.075, 0.068, 0.064], H, k=0.03, bone="head", **ag),
  ell("crest", [0.415, 0.745, 0], [0.065, 0.026, 0.036], "@crest", k=0.02, kc=0.012, rot=[0, 0, -12], bone="head", hair=0.9, **ag),
  ell("cheekR", [0.44, 0.66, 0.055], [0.06, 0.068, 0.042], H, k=0.026, kc=0.018, mirror=True, bone="head", hair=0.8, **ag),
  cone("brow", [0.487, 0.722, 0.04], [0.487, 0.722, -0.04], 0.02, 0.02, FC, k=0.014, kc=0.008, bone="head"),
  ell("browRidge", [0.494, 0.726, 0], [0.022, 0.016, 0.054], FC, k=0.012, kc=0.006, bone="head"),
  ell("browH", [0.46, 0.732, 0], [0.05, 0.03, 0.056], H, k=0.02, kc=0.008, bone="head", **ag),
  # the MUZZLE: one long deep baboon muzzle of the skin -- blue on its sides, dark beneath, all smooth-joined
  cone("muzzle", along(0.02, -0.004), along(0.17, -0.01), 0.05, 0.04, "@blue", k=0.03, kc=0.012, bone="head"),
  cone("jaw", [0.47, 0.612, 0], [0.6, 0.572, 0], 0.044, 0.03, FC, k=0.026, kc=0.01, bone="head"),
  # the cheek swellings: broad and low, blended into the muzzle's sides
  ell("swell", along(0.1, -0.004, 0.026), [0.07, 0.04, 0.026], "@blue", k=0.026, kc=0.01, rot=[0, 0, MZ], mirror=True, bone="head"),
  sph("snout", along(0.175, -0.004), 0.036, "@red", k=0.016, kc=0.008, bone="head"),
  ell("nosepad", along(0.2, 0.0), [0.011, 0.031, 0.034], "@red", k=0.01, kc=0.005, rot=[0, 0, MZ + 8], bone="head"),
  ell("nostril", add(along(0.208, 0.0), [0, 0, 0.011]), [0.004, 0.009, 0.0065], "@nostril", k=0.002, kc=0.0015, rot=[0, 0, MZ + 8], mirror=True, bone="head"),
  ell("lip", [0.615, 0.574, 0], [0.028, 0.011, 0.026], "@lip", k=0.01, kc=0.004, bone="head"),
  ell("mouth", [0.622, 0.581, 0], [0.012, 0.0035, 0.024], "@nostril", kc=0.002, op="paint", bone="head"),
  # the RED stripe painted along the bridge of the nose to the red tip
  cone("redStripe", along(0.03, 0.042), along(0.19, 0.032), 0.011, 0.017, "@red", kc=0.005, op="paint", bone="head"),
  # the dark skin under the eyes, where the muzzle meets the brow
  # the fur-coloured face between and below the eyes, where the muzzle roots
  ell("face", [0.47, 0.69, 0], [0.04, 0.04, 0.048], H, k=0.02, kc=0.008, bone="head", **ag),
  ell("eyeSkin", [0.48, 0.703, 0.022], [0.016, 0.014, 0.014], FC, kc=0.006, op="paint", mirror=True, bone="head"),
]
# the ridges: colour lines along the swellings (pale ridge tops between dark grooves), painted, not built
for i, du in enumerate((-0.016, 0.0, 0.016)):
    S += [ell(f"ridgeL{i}", along(0.095 - abs(du) * 0.8, du - 0.004, 0.05), [0.075 - abs(du) * 1.2, 0.0045, 0.035], "@blueR", kc=0.004, op="paint",
              rot=[0, 0, MZ], mirror=True, bone="head")]
for i, du in enumerate((-0.008, 0.008)):
    S += [ell(f"groove{i}", along(0.095 - abs(du) * 0.8, du - 0.004, 0.05), [0.07 - abs(du) * 1.2, 0.003, 0.035], "@blueG", kc=0.003, op="paint",
              rot=[0, 0, MZ], mirror=True, bone="head")]
S += [
  # the beard: a yellow-orange tuft of fur under the chin, and paler hair back to the throat
  ell("beard", [0.575, 0.55, 0], [0.04, 0.022, 0.026], "@beard", k=0.016, kc=0.01, rot=[0, 0, -28], bone="head", hair=0.9, pat="agouti"),
  ell("beardT", [0.52, 0.582, 0], [0.035, 0.018, 0.034], "@beardT", k=0.02, kc=0.012, bone="head", hair=0.9),
  ear("ear", [0.405, 0.71, 0.06], [-0.2, 0.3, 1], [-0.25, 1, 0], 0.026, 0.018, "@ear", "@earIn", cup=0.45, tip=0.7),
]
S += monkey_limbs(F, 1.05, thick=1.85)
# ---- the tail: a short stub held up
P = RIG["tail"]["path"]
S += [cone("tailRoot", [-0.31, 0.5, 0], [P[0][0] + 0.005, P[0][1], 0], 0.03, 0.022, H, k=0.012, kc=0.006, bone="tail", **ag)]
S += [sweep_tail(P, lambda g: 0.021 - 0.009 * g, "@tail", n=8, pat="agouti")]

cols = {"body": "#5c5446", "crest": "#4a4438", "belly": "#a8a28a", "face": "#1c1a1a", "red": "#c8282a", "blue": "#4664ae", "blueR": "#7e9cd8", "blueG": "#26346a", "beardT": "#8a8062",
        "nostril": "#1a0606", "lip": "#2a2222", "beard": "#e0b048", "ear": "#2e2a28", "earIn": "#4a3e3a", "hand": "#2a2622", "tail": "#4a4438",
        "rumpB": "#6a5ab0", "callus": "#d0607a", "eye": "#6a4418", "lid": "#2a2222", "leg": "#5c5446", "foot": "#2a2622"}
eyes = {"at": [0.483, 0.704, 0.0205], "from": [0.43, 0.704, 0.012], "r": 0.0075, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.78, "socket": 1.2}
about = ("THE MANDRILL (2026-12-19, code/tools/creaturegen/rework/mammalsA/mandrill.py, written whole on its own rig in its standing pose): "
         "the adult male, ~0.8 m head and body, ~0.55 m at the shoulder, a 7 cm tail. Heavy and stocky on stout limbs, walking on palms "
         "and soles; a BIG head, the long deep muzzle with a RED stripe down its top to a red nose-pad, BLUE swollen cheek pads either "
         "side (blended into the muzzle, the ridges painted as pale lines between dark grooves), a heavy black brow under a crest of crown hair, a YELLOW-ORANGE beard under the jaw; dark "
         "olive-brown agouti fur, paler grey beneath; the stub tail held up over the bare BLUE-VIOLET rump and its pink callosities. Variant "
         "`female`: .7 the size, the face dark with only a dusky blue-grey on the pads, a dull pink nose, a pale beard, no crest. "
         "Coats: olive-brown, darker brown.")
coats = [{"name": "olive-brown"}, {"name": "olive-brown"},
         {"name": "dark brown", "body": "#4a4238", "crest": "#3e382e", "tail": "#3e382e", "leg": "#4a4238", "belly": "#9a9282"}]
variants = {"female": {"scale": 0.7, "params": {"male": False},
                       "colors": {"red": "#7a3a40", "blue": "#3a3c4a", "blueR": "#46485a", "blueG": "#2a2a34", "beard": "#b0a070", "beardT": "#8a8466", "rumpB": "#7a5a6a", "callus": "#a8606a",
                                  "crest": "#5c5446"},
                       "sculpt": {"shape": [{"id": "crest", "r": [0.05, 0.014, 0.03]},
                                            {"id": "beard", "r": [0.035, 0.018, 0.022]}]}}}
build(N, RIG, about, cols, S, eyes=eyes, extra={"coats": coats, "variants": variants},
      mesh={"cell": 0.0065, "tris": [7600, 2400], "focus": {"head": 6, "footFL": 3, "footFR": 3, "footHL": 3, "footHR": 3}})
