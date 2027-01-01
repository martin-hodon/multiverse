# THE ROCK HYRAX (2026-11-21, rework/small/hyrax.py; Procavia): no rodent, a small cousin of the elephants -- a
# compact rabbit-sized (50 cm) loaf with NO TAIL, the back arched and the rump round, short legs, padded black soles
# and stubby toes with hoof-like nails; a BLUNT face -- a short deep muzzle, a black nose, a split upper lip -- small
# rounded ears close to the head, dark eyes with a pale spot above each, and the dark DORSAL GLAND patch mid-back.
# Grizzled brown-grey, paler below. Coats: rock hyrax, the bush (yellow-spotted) hyrax, the tree hyrax.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.085, 0.15, 0.14, 0.12, 0.118], "front": [0.075, 0.14, 0.11, 0.1, 0.1],
    "hind": [-0.115, 0.105, 0.07, 0.04], "fore": [0.1, 0.1, 0.06, 0.035],
    "radii": [0.035, 0.02, 0.015], "foot": [0.026, 0.011, 0.019], "hfoot": 1.6, "fpaw": 0.95,
    "H": [0.205, 0.168], "N": [0.276, 0.147], "nr": 0.009,
    "skull": [0.058, 0.05, 0.05], "snout": [0.038, 0.021], "cheek": [0.035, 0.03, 0.03], "ckc": [0.016, -0.016, 0.024],
    "eye": [0.24, 0.183, 0.038, 0.0095], "sink": 0.55,
    "ear": {"rig": [0.18, 0.21, 0.04, 0.175, 0.232, 0.052, 0.015, 0.01], "L": 0.022, "W": 0.019, "thick": 0.0022,
            "off": [-0.003, -0.006, -0.004], "face": [0.8, 0.12, 0.6], "cup": 0.5},
    "whisk": {"len": [0.05, 0.08], "rows": 3, "per": 3, "r": 0.0007},
    "tl": 0, "headForm": "rodent",
    "hair": 0.6, "kb": 0.55, "fleg": 1.15,
    "ftoes": {"n": 4, "L": 0.01, "r": 0.0045, "color": "@nail"}, "htoes": {"n": 3, "L": 0.011, "r": 0.005, "color": "@nail"},
    "trunk": [
        ell("rump", [-0.085, 0.152, 0], [0.14, 0.12, 0.118], "@body", k=0.045, pat="agouti"),
        ell("loin", [-0.005, 0.165, 0], [0.11, 0.11, 0.108], "@body", k=0.045, pat="agouti"),
        ell("chest", [0.08, 0.142, 0], [0.105, 0.098, 0.098], "@front", k=0.04, pat="agouti"),
        ell("belly", [-0.005, 0.085, 0], [0.14, 0.042, 0.08], "@belly", k=0.03, kc=0.012),
    ],
    "set": {"neck": {"pat": "agouti", "r": [0.065, 0.06, 0.064]}, "skull": {"pat": "agouti"}, "thigh": {"pat": "agouti"}, "arm": {"pat": "agouti"},
            "noseTip": {"r": [0.008, 0.008, 0.011], "wet": 0.3}},
}
cols = {"body": "#6e5e4c", "front": "#706050", "head": "#6a5a48", "cheek": "#786856", "belly": "#b4a48c", "muzzle": "#5e5040", "pad": "#5a4c40",
        "chin": "#a89880", "nose": "#141010", "tooth": "#e0d8c8", "ear": "#5e4e3e", "earIn": "#4a3c30", "leg": "#64544a", "foot": "#1e1a18",
        "hand": "#1e1a18", "nail": "#2a2622", "lid": "#141010", "eye": "#1a0e08", "whisker": "#1a1614", "gland": "#1e1814", "glandR": "#c8a86a",
        "brow": "#d8ccb4"}
def extra(J, R, eyes):
    e = eyes["at"]
    return [
        # the DORSAL GLAND: a dark patch mid-back in a ring of paler hair (yellow in the bush hyrax)
        paint("glandR", [-0.02, 0.272, 0], [0.032, 0.014, 0.026], "@glandR", 0.006),
        paint("gland", [-0.02, 0.276, 0], [0.018, 0.012, 0.014], "@gland", 0.004),
        paint("brow", add(e, [-0.004, 0.017, -0.002]), [0.011, 0.006, 0.008], "@brow", 0.003, bone="head", mirror=True),
        # the split upper lip under the nose
        cone("cleft", [0.274, 0.14, 0], [0.272, 0.127, 0], 0.0018, 0.0014, "@nose", k=0.001, kc=0.0005, bone="head", op="sub"),
    ]
coats = [{"name": "rock hyrax"}, {"name": "rock hyrax"},
         {"name": "bush hyrax", "scale": 0.85, "body": "#8a8072", "front": "#8c8274", "head": "#868070", "cheek": "#948a7c", "belly": "#e8e0d0", "glandR": "#e8d8a8",
          "gland": "#e0c890", "brow": "#f0ece4"},
         {"name": "tree hyrax", "body": "#4e4236", "front": "#504438", "head": "#4c4034", "cheek": "#5a4e40", "belly": "#a89a84", "glandR": "#ece4d4", "gland": "#ece4d4",
          "brow": "#ece4d4"}]
about = ("a ROCK HYRAX (2026-11-21, code/tools/creaturegen/rework/small/hyrax.py, slib.py's quadruped template): 50 cm, a compact tailless "
         "loaf, the back arched and the rump round, short legs on black padded soles with stubby nailed toes; a blunt face -- a "
         "short deep muzzle, black nose, split lip -- small round ears close to the head, a pale spot over each eye, and the dark "
         "dorsal gland patch in its ring mid-back; grizzled brown-grey. Coats: rock, bush (yellow-spotted, 0.85x), tree hyrax")
build_quad("hyrax", P, cols, extra, about, coats=coats, extra={"shy": 7})
if "--shot" in sys.argv: shot("hyrax")
