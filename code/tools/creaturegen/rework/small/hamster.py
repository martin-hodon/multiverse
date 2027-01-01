# THE GOLDEN (SYRIAN) HAMSTER (2026-11-21, rework/small/hamster.py): a round BALL of a rodent -- 15 cm, the body as
# deep and broad as it is long nearly, no neck to speak of, the legs so short only the pink feet show; the face short,
# blunt and rounded, the CHEEK POUCHES swelling the sides of the head back to the shoulders; big dark bulging eyes;
# small ROUND upright ears, thin and greyish-pink; a stub of a tail lost in the rump's fur. Golden above, white beneath,
# the white running up onto the cheeks, a dark flash from the cheek back toward the shoulder. Coats: golden, cream,
# white (dark-eared), black-banded, and the Djungarian dwarf (grey with a dark stripe down the back, much smaller).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.028, 0.044, 0.046, 0.041, 0.043], "front": [0.022, 0.041, 0.038, 0.035, 0.037],
    "hind": [-0.038, 0.026, 0.024, 0.006], "fore": [0.03, 0.025, 0.02, 0.006],
    "radii": [0.011, 0.0055, 0.0042], "foot": [0.0085, 0.003, 0.0055], "hfoot": 1.8, "fpaw": 0.9,
    "H": [0.054, 0.052], "N": [0.0875, 0.044], "nr": 0.0034,
    "skull": [0.026, 0.0225, 0.022], "snout": [0.0155, 0.0062], "cheek": [0.021, 0.018, 0.0165], "ckc": [-0.004, -0.011, 0.015],
    "eye": [0.0705, 0.0575, 0.0148, 0.0044], "sink": 0.5, "socket": 1.1,
    "ear": {"rig": [0.045, 0.07, 0.0145, 0.042, 0.084, 0.019, 0.006, 0.003], "L": 0.0155, "W": 0.0105, "thick": 0.0008,
            "off": [-0.001, -0.003, -0.002], "face": [0.85, 0.05, 0.52], "cup": 0.55},
    "tail": {"phi": 205, "turn": 10, "len": 0.008, "r": [0.0038, 0.0022], "pts": 6, "start": [-0.07, 0.046], "end": ""},
    "whisk": {"len": [0.018, 0.03], "rows": 4, "per": 4},
    "tl": 0.0035, "tw": 0.0034,
    "hair": 0.5, "kb": 0.6,
    "trunk": [
        ell("rump", [-0.026, 0.046, 0], [0.046, 0.042, 0.044], "@body", k=0.02),
        ell("loin", [0.0, 0.049, 0], [0.04, 0.04, 0.042], "@body", k=0.02),
        ell("chest", [0.024, 0.041, 0], [0.034, 0.034, 0.036], "@front", k=0.018),
        ell("belly", [-0.004, 0.022, 0], [0.05, 0.019, 0.034], "@belly", k=0.012, kc=0.004),
    ],
    "set": {"throat": {"r": [0.024, 0.016, 0.022]}, "neck": {"r": [0.03, 0.028, 0.03]}},
}
cols = {"body": "#c98a46", "front": "#cc8e4a", "head": "#c88845", "cheek": "#f2ebdf", "belly": "#f3ede3", "muzzle": "#d39a5c", "pad": "#ecdccb",
        "chin": "#f3ede3", "nose": "#d89a9a", "tooth": "#e8c47a", "ear": "#b09088", "earIn": "#d8aaa4", "leg": "#e8d8c8", "foot": "#f0c4b4",
        "hand": "#f0c4b4", "tail": "#d8a070", "lid": "#2a1c14", "eye": "#0a0606", "whisker": "#efe6da", "flash": "#5a3a26", "stripe": "#c98a46",
        "crown": "#b87a3a"}
def extra(J, R, eyes):
    Hd = J["head"]
    return [
        # the dark flash from behind the cheek pouch down toward the shoulder, the white cheek before it
        paint("flash", [0.033, 0.043, 0.036], [0.009, 0.0035, 0.01], "@flash", 0.002, rot=[0, 0, -35], mirror=True),
        paint("cheekW", [0.06, 0.04, 0.02], [0.022, 0.012, 0.012], "@cheek", 0.004, bone="head", mirror=True),
        paint("crown", [0.05, 0.068, 0], [0.024, 0.008, 0.016], "@crown", 0.006, bone="head"),
        # the Djungarian's stripe (in the golden coats the coat's own colour)
        paint("stripe", [-0.01, 0.09, 0], [0.06, 0.008, 0.004], "@stripe", 0.0025),
    ]
coats = [{"name": "golden"}, {"name": "golden"},
         {"name": "cream", "body": "#e6c896", "front": "#e8cc9c", "head": "#e4c692", "muzzle": "#ead2a4", "crown": "#dcbc88", "stripe": "#e6c896", "flash": "#c8a878", "tail": "#e8cfa4"},
         {"name": "dark-eared white", "body": "#f0ece4", "front": "#f0ece4", "head": "#f0ece4", "muzzle": "#f2eee8", "crown": "#ece8e0", "stripe": "#f0ece4", "flash": "#e8e2d8",
          "ear": "#5a4a48", "tail": "#f0ece4", "eye": "#4a1010"},
         {"name": "black", "body": "#2e2a28", "front": "#302c2a", "head": "#2e2a28", "muzzle": "#3a3432", "crown": "#2a2624", "stripe": "#2e2a28", "flash": "#1e1a18",
          "cheek": "#3a3634", "belly": "#4a4644", "chin": "#4a4644", "tail": "#3a3432"},
         {"name": "Djungarian dwarf", "scale": 0.6, "body": "#8a8478", "front": "#8c867a", "head": "#888276", "muzzle": "#9a9488", "crown": "#7e786c",
          "stripe": "#2e2a26", "flash": "#5a544c", "tail": "#9a9488", "ear": "#7a6e68"}]
about = ("a GOLDEN (Syrian) HAMSTER (2026-11-21, code/tools/creaturegen/rework/small/hamster.py, slib.py's quadruped template): 15 cm, a "
         "round ball of a body nearly as deep as it is long, no neck, the legs so short only the pink feet show; a short blunt face, "
         "the cheek pouches swelling the head's sides back to the shoulders; big dark eyes, small round upright ears; a stub of a "
         "tail in the fur. Golden over white, the white up onto the cheeks, a dark flash behind them. Coats: golden, cream, "
         "dark-eared white, black, the Djungarian dwarf (0.6x, grey, a dark stripe down the back)")
build_quad("hamster", P, cols, extra, about, coats=coats)
if "--shot" in sys.argv: shot("hamster")
