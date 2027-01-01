# THE AARDVARK (2026-11-21, rework/bigmam/aardvark.py): 1.1 m head and body, a 55 cm tail, 60 cm at the shoulder, 65 at
# the hips. What makes it the aardvark ("earth pig"), not an anteater: a heavy ARCHED BACK, highest over the loins and
# falling to a low, thick-necked front; a long head running out into a long TUBULAR, PIG-LIKE SNOUT, nearly straight and
# ending in a blunt flat disc with the nostrils in it; long, upright, tube-like RABBIT EARS (18 cm), pinkish and thin-
# haired; a THICK, muscular, KANGAROO-LIKE TAIL, broad at the root and tapering to a point, carried low; stout legs, the
# hind ones longer, the forefeet four strong spade claws, the hind five; sparsely haired skin, yellowish pink-grey
# (often reddened by the soil), the legs with darker brown hair. Written whole on bigA_lib's quadruped template.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bigA_lib import *

H, N = [0.66, 0.5], [1.0, 0.33]
P = {
    "rear": [-0.28, 0.5, 0.32, 0.24, 0.22], "front": [0.22, 0.45, 0.25, 0.2, 0.18],
    "hind": [-0.36, 0.44, 0.11, 0.22], "fore": [0.29, 0.38, 0.1, 0.18],
    "radii": [0.095, 0.062, 0.044], "foot": [0.07, 0.024, 0.05], "hfoot": 1.5, "hfootW": 0.85, "fpaw": 1.1,
    "neck": [0.4, 0.46, 0, 0.6, 0.49, 0, 0.16, 0.12],
    "H": H, "N": N, "nr": 0.032,
    "skull": [0.13, 0.1, 0.09], "snout": [0.072, 0.04], "snA": [0.06, -0.02],
    "eye": [0.7, 0.56, 0.072, 0.013], "sink": 0.5, "socket": 1.2,
    "ear": {"rig": [0.64, 0.6, 0.05, 0.6, 0.78, 0.09, 0.04, 0.03], "L": 0.18, "W": 0.05, "up": [-0.32, 1, 0.25],
            "face": [0.8, 0.05, 0.6], "thick": 0.009, "cup": 0.5, "tipness": 0.85, "rootHalf": 0.75, "off": [0.0, -0.02, -0.01]},
    "tl": 0, "headForm": "rodent", "headTurn": 20, "shy": 8,
    "tail": {"start": [-0.57, 0.46], "phi": 212, "turn": 18, "len": 0.55, "r": [0.1, 0.012], "pow": 1.25, "n": 6, "sway": 8, "speed": 0.5,
             "pts": 18, "k": 0.06, "kc": 0.02, "lead": 0.12},
    "ftoes": {"n": 4, "L": 0.03, "r": 0.013, "spread": 0.05, "claw": "@claw", "clawL": 0.055, "color": "@foot"},
    "htoes": {"n": 5, "L": 0.03, "r": 0.012, "spread": 0.055, "claw": "@claw", "clawL": 0.04, "color": "@foot"},
    "trunk": [
        ell("rump", [-0.3, 0.52, 0], [0.31, 0.235, 0.21], "@body", k=0.08, hair=0.35, pat="coarse", frame="body"),
        ell("loin", [-0.06, 0.53, 0], [0.26, 0.22, 0.205], "@body", k=0.08, hair=0.35, pat="coarse", frame="body"),
        ell("chest", [0.22, 0.45, 0], [0.25, 0.185, 0.18], "@body", k=0.08, hair=0.35, pat="coarse", frame="body"),
        ell("shoulder", [0.26, 0.48, 0.08], [0.13, 0.15, 0.09], "@body", k=0.06, mirror=True, hair=0.35),
        ell("haunch", [-0.36, 0.47, 0.1], [0.17, 0.19, 0.11], "@body", k=0.07, mirror=True, hair=0.35),
        ell("belly", [-0.04, 0.38, 0], [0.34, 0.12, 0.17], "@belly", k=0.07, kc=0.03, hair=0.3),
        ell("nape", [0.47, 0.5, 0], [0.14, 0.12, 0.12], "@body", k=0.08, hair=0.35, pat="coarse", frame="body"),
    ],
    "drop": ("whiskerPad", "lip", "cheek"),
    "set": {"arm": {"color": "@body", "hair": 0.5}, "thigh": {"color": "@body", "hair": 0.4}, "forearm": {"hair": 0.8}, "shin": {"hair": 0.8},
            "skull": {"color": "@head"}, "bridge": {"color": "@head"}, "snout": {"color": "@snout"}, "jaw": {"color": "@chin"},
            "noseTip": {"color": "@nose"}, "neck": {"color": "@body"}},
}
cols = {"body": "#857060", "front": "#857060", "belly": "#94806e", "head": "#8c7766", "snout": "#968070", "nose": "#946a5e",
        "leg": "#6e5040", "foot": "#5a4034", "hand": "#5a4034", "claw": "#3a3028", "ear": "#86695c", "earIn": "#a88070",
        "lid": "#5a4038", "eye": "#0a0706", "muzzle": "#c0a494", "chin": "#947e6c", "pad": "#c0a494", "cheek": "#b8a08c",
        "tail": "#857060", "tooth": "#e8e0d0", "nostril": "#3a2622"}

def extra(J, R, eyes):
    S = []
    # the SNOUT's end: a blunt flat disc, a little wider than the tube (the pig's), the nostrils in its face
    S += [ell("disc", [N[0] - 0.012, N[1], 0], [0.022, 0.044, 0.046], "@nose", k=0.014, kc=0.006, bone="head", rot=[0, 0, 18]),
          ell("nostril", [N[0] + 0.006, N[1] + 0.006, 0.018], [0.008, 0.012, 0.008], "@nostril", k=0.004, bone="head", op="sub", mirror=True),
          ell("mouth", [N[0] - 0.06, N[1] - 0.035, 0], [0.05, 0.005, 0.02], "@nostril", k=0.004, bone="head", op="sub")]
    # the head deep behind the eyes, the cheeks full; the snout tube nearly straight
    S += [ell("jowl", [H[0] + 0.02, H[1] - 0.06, 0.04], [0.09, 0.07, 0.05], "@head", k=0.05, bone="head", mirror=True)]
    # the darker brown hair on the legs below the elbows and knees: paint, so the skin's sparse yellow-grey stays above
    S += [paint("legHairF", ["$legFLl", 0, -0.13, 0], [0.06, 0.11, 0.06], "@leg", kc=0.03, bone="legFLl", mirror=True),
          paint("legHairH", ["$legHLl", 0, -0.1, 0], [0.07, 0.13, 0.07], "@leg", kc=0.03, bone="legHLl", mirror=True)]
    return S

coats = [{"name": "yellow-grey"},
         {"name": "red earth", "body": "#a87e66", "front": "#a87e66", "belly": "#b88e76", "head": "#ae8670", "tail": "#a87e66", "snout": "#b48e7a"},
         {"name": "grey", "body": "#9e948c", "front": "#9e948c", "belly": "#aea49c", "head": "#a49a92", "tail": "#9e948c", "snout": "#ae9e96"}]
about = ("an AARDVARK (2026-11-21, code/tools/creaturegen/rework/bigmam/aardvark.py, on bigA_lib's quadruped template -- no longer a "
         "re-coloured giant anteater): 1.1 m and a 55 cm tail, 60 cm at the shoulder; a heavy arched back highest over the loins, "
         "a short thick neck; the long head running out into a long tubular pig-like snout ending in a blunt flat disc with the "
         "nostrils; long upright tube-like rabbit ears; a thick muscular kangaroo-like tail tapering to a point, carried low; "
         "stout legs with darker brown hair, four spade claws in front, five behind; sparse-haired yellowish pink-grey skin. "
         "Coats: yellow-grey, red earth, grey")
build_quad("aardvark", P, cols, extra, about, coats=coats, shade={"back": 0.94, "belly": 1.06, "on": "@body"},
           mesh={"tris": [6000, 1800], "focus": {"head": 5, "footFL": 2, "footHL": 2}})
if "--shot" in sys.argv: shot("aardvark")
