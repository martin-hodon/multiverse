# THE EUROPEAN RABBIT (Oryctolagus cuniculus; 2026-12-20, rework/living3/rabbit.py, small/slib.py's quadruped template).
# What makes it a rabbit and not the brown hare (mammals/hare): SMALLER and ROUNDER (40 cm head-body, 1.6 kg), crouched,
# the back one round arch from the nape to a broad rump; SHORTER ears (7 cm, about the head's length, NO black tips --
# only a thin dark rim) held up in a V; SHORTER legs, the long hind feet flat on the ground under the haunch; a round
# blunt head with big dark-brown eyes in a pale ring, a soft whiskered muzzle split by the Y of the nose and lip; the
# SCUT a fluffy round tail held up, WHITE beneath and showing white as it runs, brown-grey on top. Wild coat agouti
# grey-brown, a RUFOUS patch on the nape, the chest and flanks warmer, the belly and chin white. Coats: wild agouti,
# the white domestic rabbit (pink-red eyes), a domestic black, a brown-and-white "Dutch" (a white blaze and collar).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l3lib import *
from slib import ell, paint, sph, add, lerp

P = {
    "rear": [-0.085, 0.158, 0.108, 0.088, 0.078], "front": [0.06, 0.138, 0.076, 0.066, 0.058],
    "hind": [-0.1, 0.112, 0.046, 0.058], "fore": [0.085, 0.102, 0.032, 0.046],
    "radii": [0.026, 0.0125, 0.0085], "foot": [0.019, 0.012, 0.0125], "hfoot": 2.2, "hfootW": 0.9, "fpaw": 1.0, "fleg": 0.95,
    "H": [0.168, 0.205], "N": [0.226, 0.181], "nr": 0.0068,
    "skull": [0.05, 0.043, 0.04], "snout": [0.031, 0.021], "cheek": [0.032, 0.028, 0.024],
    "skc": [-0.004, 0.004], "ckc": [0.012, -0.012, 0.017],
    "eye": [0.19, 0.213, 0.0305, 0.0108], "sink": 0.52, "socket": 1.1,
    "ear": {"rig": [0.152, 0.246, 0.017, 0.127, 0.315, 0.034, 0.022, 0.006], "L": 0.072, "W": 0.0195, "thick": 0.0017,
            "off": [-0.002, -0.006, -0.004], "face": [0.75, 0.05, 0.66], "cup": 0.7, "tipness": 1.05, "rootHalf": 0.7},
    "tail": {"phi": 140, "turn": -30, "len": 0.035, "r": [0.02, 0.016], "n": 2, "sway": 8},
    "whisk": {"len": [0.05, 0.075], "rows": 4, "per": 3, "r": 0.0003},
    "tl": 0.006, "tw": 0.006,
    "hair": 0.6, "kb": 0.6,
    "headForm": "rodent", "shy": 9, "headTurn": 26,
    "ftoes": {"n": 0}, "htoes": {"n": 0},
    "rigX": {"gaits": {"walk": {"offsets": [0, 0.4, 3.1416, 3.4416]}, "run": {"offsets": [0, 0.3, 3.1416, 3.3416]}}},
    "trunk": [
        ell("rump", [-0.088, 0.162, 0], [0.105, 0.09, 0.08], "@body", k=0.034, pat="agouti", hair=0.6),
        ell("loin", [-0.01, 0.168, 0], [0.085, 0.072, 0.068], "@body", k=0.032, pat="agouti", hair=0.6),
        ell("chest", [0.07, 0.14, 0], [0.068, 0.062, 0.056], "@front", k=0.03, pat="agouti", hair=0.6),
        ell("belly", [-0.02, 0.094, 0], [0.09, 0.03, 0.04], "@belly", k=0.02, kc=0.01),
        ell("haunch", [-0.088, 0.088, 0.052], [0.088, 0.074, 0.04], "@body", k=0.03, rot=[0, 0, 18], mirror=True, pat="agouti"),
    ],
    "drop": ["tail"],
    "set": {"neck": {"pat": "agouti"}, "skull": {"pat": "agouti"}, "thigh": {"pat": "agouti"}, "bridge": {"pat": "agouti"},
            "cheek": {"pat": "agouti"}},
}
cols = {"body": "#857360", "front": "#86745f", "head": "#83705c", "cheek": "#8e7a64", "belly": "#ebe6dc", "muzzle": "#8c7a66", "pad": "#c8baa8",
        "chin": "#eee8de", "nose": "#8a6a60", "tooth": "#f0e8d8", "ear": "#80705e", "earIn": "#c4a898", "leg": "#837261", "foot": "#857462",
        "hand": "#857462", "tail": "#f2eee6", "tailTop": "#6e5e4e", "lid": "#2e2218", "eye": "#24140c", "whisker": "#e8e2d8",
        "ring": "#d6c8b2", "sole": "#cbbca6", "nape": "#b07a4c", "rim": "#3a2e24"}
def extra(J, R, eyes):
    T = J["tail"]; e = eyes["at"]
    out = [
        # the SCUT: a round fluffy tail held up, white below, the top brown-grey
        sph("scut", add(T, [-0.012, 0.012, 0]), 0.024, "@tail", k=0.01, bone="tail", hair=1),
        ell("scutTop", add(T, [-0.014, 0.027, 0]), [0.02, 0.011, 0.018], "@tailTop", k=0.004, kc=0.003, bone="tail", hair=1),
        # the pale ring round the eye, the rufous nape
        paint("eyeRing", e, [0.016, 0.0135, 0.01], "@ring", 0.003, bone="head", mirror=True),
        paint("nape", add(J["neck"], [0.01, 0.045, 0]), [0.045, 0.022, 0.04], "@nape", 0.012, bone="neck"),
        # the nose's Y: a short cleft down from the nose to the split lip
        # the SOLES pale beneath only (the feet fur-coloured on top), the hind foot's sole the long one under the haunch
        paint("soleH", add(J["footHL"], [0.035, -0.006, 0]), [0.05, 0.006, 0.014], "@sole", 0.003, bone="footHL", mirror=True),
        paint("soleF", add(J["footFL"], [0.01, -0.006, 0]), [0.02, 0.005, 0.012], "@sole", 0.003, bone="footFL", mirror=True),
        paint("cleft", add(J["head"], [0.058, -0.031, 0]), [0.0025, 0.009, 0.0016], "@rim", 0.001, bone="head"),
    ]
    return out
coats = [{"name": "wild"}, {"name": "wild"}, {"name": "wild"},
         {"name": "white", "body": "#f3f0ea", "front": "#f3f0ea", "head": "#f3f0ea", "cheek": "#f5f2ec", "muzzle": "#f3f0ea", "pad": "#f0ece6",
          "belly": "#f6f4f0", "chin": "#f6f4f0", "leg": "#f2eee8", "foot": "#eeeae4", "hand": "#eeeae4", "ear": "#efe8e2", "earIn": "#f0c8c4",
          "tailTop": "#f0ece6", "ring": "#f3f0ea", "nape": "#f2eee8", "rim": "#e8d8d4", "eye": "#b01c24", "lid": "#d8a8a8", "nose": "#e0a8a8"},
         {"name": "black", "body": "#2a2624", "front": "#2c2826", "head": "#2a2624", "cheek": "#302c2a", "muzzle": "#302c2a", "pad": "#3a3634",
          "belly": "#3a3634", "chin": "#3c3836", "leg": "#2e2a28", "foot": "#34302e", "hand": "#34302e", "ear": "#2a2624", "earIn": "#4a3c3a",
          "tail": "#3a3634", "tailTop": "#262220", "ring": "#2a2624", "nape": "#2a2624"},
         {"name": "brown", "body": "#7a5638", "front": "#80593a", "head": "#7a5638", "cheek": "#82603e", "muzzle": "#86664a", "ear": "#704e34",
          "nape": "#7a5638", "ring": "#9a7a5a", "tailTop": "#6a4a30"}]
about = ("THE EUROPEAN RABBIT, Oryctolagus cuniculus (2026-12-20, code/tools/creaturegen/rework/living3/rabbit.py, small/slib.py's "
         "quadruped template, written whole): 40 cm head-body, smaller and rounder than the hare, crouched, the back one arch to "
         "a broad rump; ears 7 cm (about the head's length) with no black tips, held up in a V; shorter legs, the long hind feet "
         "flat under the haunch; a round blunt head, big dark eyes in a pale ring, a soft whiskered muzzle; the SCUT round and "
         "held up, white beneath, brown-grey on top. Agouti grey-brown, a rufous nape, white belly and chin. Coats: wild, the "
         "white domestic (red eyes), black, brown. It bounds (fore pair and hind pair each together).")
build_quad("rabbit", P, cols, extra, about, coats=coats, scx={"patScale": 0.12},
           mesh={"tris": [5600, 1500], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
check("creatures/mammals/rabbit")
if "--shot" in sys.argv: shot("creatures/mammals/rabbit", "rabbit", sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
