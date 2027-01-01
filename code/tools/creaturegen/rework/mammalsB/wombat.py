# THE COMMON WOMBAT (2026-12-19, rework/mammalsB/wombat.py, slib.py's quadruped template): a BARREL on stumps -- 1 m
# nose to rump and 30 kg, the body as broad as it is deep, carried a hand's breadth off the ground on very short, thick,
# bowed legs with broad spade-clawed paws; the rump a round hard plate with NO visible tail; a BIG BLUNT head, broad and
# flat-topped, set straight onto the shoulders, the face short and square with a large NAKED, GRANULAR black nose; small
# beady eyes far apart; SMALL rounded-triangular ears on the top corners of the head. Coarse grizzled grey-brown fur.
# Coats: grey-brown, sandy (Tasmanian/island), near-black, and the southern hairy-nosed wombat (silky grey, the muzzle
# furred, the ears longer and more pointed).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.17, 0.24, 0.22, 0.19, 0.2], "front": [0.13, 0.23, 0.2, 0.17, 0.18],
    "hind": [-0.24, 0.16, 0.13, 0.06], "fore": [0.17, 0.15, 0.12, 0.055],
    "radii": [0.075, 0.048, 0.036], "foot": [0.05, 0.018, 0.036], "hfoot": 1.5, "fpaw": 1.0, "hfootW": 0.85,
    "H": [0.34, 0.275], "N": [0.495, 0.215], "nr": 0.032,
    "headForm": "rodent",
    "skull": [0.118, 0.097, 0.13], "snout": [0.09, 0.072], "cheek": [0.08, 0.068, 0.07], "ckc": [0.035, -0.045, 0.065],
    "snA": [0.03, -0.02], "skc": [-0.01, 0.0],
    "eye": [0.425, 0.292, 0.088, 0.0095], "sink": 0.6, "socket": 1.05,
    "ear": {"rig": [0.31, 0.36, 0.085, 0.29, 0.41, 0.115, 0.028, 0.01], "L": 0.058, "W": 0.036, "thick": 0.0035,
            "up": [-0.2, 0.9, 0.38], "off": [-0.004, -0.014, -0.012], "face": [0.85, 0.1, 0.5], "cup": 0.5, "tipness": 0.55},
    "whisk": {"len": [0.05, 0.08], "rows": 3, "per": 3, "r": 0.0009},
    "tl": 0.012, "tw": 0.02,
    "hair": 0.8, "fleg": 1.25, "thigh": 1.15, "neckZ": 1.25,
    "ftoes": {"n": 5, "claw": "@claw", "clawL": 0.022, "L": 0.02, "r": 0.011}, "htoes": {"n": 5, "claw": "@claw", "clawL": 0.016, "L": 0.018, "r": 0.01},
    "trunk": [
        ell("rump", [-0.17, 0.245, 0], [0.22, 0.195, 0.205], "@body", k=0.07, pat="agouti", hair=0.8),
        ell("rumpPlate", [-0.29, 0.25, 0], [0.13, 0.16, 0.175], "@body", k=0.06, pat="agouti", hair=0.8),
        ell("loin", [-0.03, 0.26, 0], [0.2, 0.185, 0.2], "@body", k=0.07, pat="agouti", hair=0.8),
        ell("chest", [0.15, 0.23, 0], [0.18, 0.165, 0.175], "@front", k=0.06, pat="agouti", hair=0.8),
        ell("belly", [-0.03, 0.13, 0], [0.26, 0.07, 0.16], "@belly", k=0.05, kc=0.02),
    ],
    "set": {"neck": {"r": [0.12, 0.125, 0.15], "pat": "agouti", "hair": 0}, "arm": {"k": 0.07, "pat": "agouti"}, "throat": {"r": [0.1, 0.06, 0.1]},
            "skull": {"pat": "agouti"}, "thigh": {"pat": "agouti"},
            "noseTip": {"r": [0.024, 0.032, 0.046], "wet": 0.1}},
}
cols = {"body": "#6e6456", "front": "#6c6254", "head": "#6a6052", "cheek": "#706658", "belly": "#5e564a", "muzzle": "#5c544a", "pad": "#5a5248",
        "chin": "#6e665a", "nose": "#1a1816", "tooth": "#d8c8a0", "ear": "#5a5246", "earIn": "#3e3832", "leg": "#544c42", "foot": "#3a342e",
        "hand": "#3a342e", "claw": "#24201c", "lid": "#1c1814", "eye": "#0a0606", "whisker": "#1e1a18", "noseRim": "#2a2622"}
def extra(J, R, eyes):
    return [
        # the NAKED GRANULAR NOSE: a broad black pad over the whole front of the muzzle, the nostrils two dark slits
        ell("nosePad", [0.518, 0.224, 0], [0.022, 0.042, 0.056], "@nose", k=0.01, kc=0.002, bone="head", wet=0.04),
        ell("nostril", [0.54, 0.214, 0.02], [0.008, 0.012, 0.009], "#050404", k=0.002, bone="head", op="sub", rot=[0, 0, 0], mirror=True),
        # the brow: flat and broad, a little ridge over each small eye
        ell("brow", [0.41, 0.315, 0.07], [0.05, 0.022, 0.04], "@head", k=0.02, bone="head", mirror=True, pat="agouti"),
        paint("chinDark", [0.445, 0.18, 0], [0.05, 0.03, 0.05], "@muzzle", 0.015, bone="head"),
    ]
coats = [{"name": "grey-brown"}, {"name": "grey-brown"},
         {"name": "sandy", "body": "#9a8466", "front": "#988264", "head": "#94805f", "cheek": "#9c8768", "belly": "#8a765a", "leg": "#7e6a52", "ear": "#86725a"},
         {"name": "near-black", "body": "#3a3430", "front": "#3a3430", "head": "#38322e", "cheek": "#3e3834", "belly": "#36302c", "leg": "#2e2a26", "ear": "#34302c"},
         {"name": "southern hairy-nosed", "body": "#8a8680", "front": "#8a8680", "head": "#86827c", "cheek": "#9a968e", "belly": "#a8a49c", "leg": "#7a766e",
          "muzzle": "#a8a49c", "nose": "#5a5450", "ear": "#7e7a72", "earIn": "#c8c0b8"}]
about = ("a COMMON WOMBAT (2026-12-19, code/tools/creaturegen/rework/mammalsB/wombat.py, slib.py's quadruped template): 1 m nose to rump, "
         "a barrel as broad as it is deep low on very short thick bowed legs with broad five-clawed digging paws; the rump a round "
         "hard plate, no visible tail; a big blunt flat-topped head set straight on the shoulders, the face short and square with a "
         "large naked granular black nose; small beady eyes far apart, small rounded-triangular ears on the head's top corners; "
         "coarse grizzled grey-brown fur. Coats: grey-brown, sandy, near-black, southern hairy-nosed (silky grey, furred pale muzzle)")
build_quad("wombat", P, cols, extra, about, coats=coats, extra={"shy": 3},
           mesh={"tris": [6000, 1600], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
check("wombat")
if "--shot" in sys.argv: render("wombat")
