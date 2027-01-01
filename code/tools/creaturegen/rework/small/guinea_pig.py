# THE GUINEA PIG (2026-11-21, rework/small/guinea_pig.py; the domestic cavy): a 25 cm brick of a rodent with NO TAIL,
# the rump rounded off square; very short legs (four toes in front, three behind); a big BLUNT head, deep and round-
# nosed, joined to the body with no neck; large eyes on the sides; small thin drooping PETAL ears. Its coats are its
# look: in PATCHES -- tortoiseshell-and-white, Dutch (a white blaze and band), self colours, and the agouti of the wild
# cavy; the Abyssinian's ROSETTES (a rough coat whorled into ridges) are its own variant.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.05, 0.066, 0.075, 0.06, 0.062], "front": [0.04, 0.062, 0.06, 0.052, 0.054],
    "hind": [-0.065, 0.042, 0.036, 0.012], "fore": [0.058, 0.04, 0.032, 0.011],
    "radii": [0.016, 0.0085, 0.006], "foot": [0.012, 0.0048, 0.0078], "hfoot": 1.6, "fpaw": 0.9,
    "H": [0.103, 0.084], "N": [0.1505, 0.07], "nr": 0.0052,
    "skull": [0.04, 0.034, 0.032], "snout": [0.027, 0.0145], "cheek": [0.026, 0.022, 0.02], "ckc": [0.012, -0.012, 0.016],
    "snA": [0.012, -0.004],
    "eye": [0.124, 0.093, 0.0245, 0.0066], "sink": 0.5,
    "ear": {"rig": [0.088, 0.112, 0.026, 0.084, 0.118, 0.04, 0.01, 0.006], "L": 0.017, "W": 0.0135, "thick": 0.0009,
            "up": [-0.25, 0.35, 0.9], "face": [0.35, 0.85, 0.1], "off": [0.0, -0.003, -0.004], "cup": 0.35, "tipness": 1.0},
    "whisk": {"len": [0.03, 0.045], "rows": 4, "per": 4, "r": 0.0004},
    "tl": 0.005, "tw": 0.0045,
    "hair": 0.5, "kb": 0.6,
    "ftoes": {"n": 4}, "htoes": {"n": 3},
    "trunk": [
        ell("rump", [-0.05, 0.067, 0], [0.074, 0.06, 0.062], "@body", k=0.028),
        ell("loin", [-0.005, 0.072, 0], [0.06, 0.057, 0.06], "@body", k=0.028),
        ell("chest", [0.042, 0.063, 0], [0.058, 0.052, 0.054], "@front", k=0.025),
        ell("belly", [-0.004, 0.034, 0], [0.085, 0.024, 0.044], "@belly", k=0.016, kc=0.006),
    ],
    "set": {"neck": {"r": [0.045, 0.042, 0.045]}, "throat": {"r": [0.036, 0.024, 0.034]}},
}
cols = {"body": "#f2ede6", "front": "#f2ede6", "head": "#c8783a", "cheek": "#cc7e40", "belly": "#efe8de", "muzzle": "#f0ebe4", "pad": "#ece2d8",
        "chin": "#f0ebe4", "nose": "#c89090", "tooth": "#f0ece0", "ear": "#7a4a2e", "earIn": "#c09080", "leg": "#efe8de", "foot": "#e8c4b8",
        "hand": "#e8c4b8", "lid": "#2a1e16", "eye": "#0a0606", "whisker": "#efe8de", "pA": "#c8783a", "pB": "#1e1a18", "pC": "#c8783a"}
def extra(J, R, eyes):
    # THE PATCHES (tortoiseshell-and-white): big soft-edged blocks of colour over the white -- a ginger head (the blaze
    # white), a black saddle, a ginger rump, set a little differently each side
    return [
        paint("blaze", [0.14, 0.088, 0], [0.04, 0.026, 0.008], "@muzzle", 0.003, bone="head"),
        paint("saddleL", [0.0, 0.09, 0.03], [0.03, 0.05, 0.045], "@pB", 0.004, rot=[0, 0, 15]),
        paint("saddleR", [0.03, 0.085, -0.03], [0.026, 0.05, 0.04], "@pA", 0.004, rot=[0, 0, -10]),
        paint("rumpL", [-0.085, 0.07, 0.03], [0.04, 0.05, 0.045], "@pA", 0.004),
        paint("rumpR", [-0.07, 0.08, -0.03], [0.035, 0.045, 0.045], "@pB", 0.004),
        paint("rumpTop", [-0.06, 0.12, 0], [0.04, 0.02, 0.03], "@pC", 0.004),
    ]
coats = [{"name": "tortoiseshell and white"}, {"name": "tortoiseshell and white"},
         {"name": "Dutch", "head": "#1e1a18", "cheek": "#1e1a18", "ear": "#1e1a18", "pA": "#f2ede6", "pB": "#f2ede6", "pC": "#1e1a18"},
         {"name": "self cream", "body": "#ecd4a8", "front": "#ecd4a8", "head": "#e8cc9c", "cheek": "#e8cc9c", "muzzle": "#efdcb8", "belly": "#f0e0c4",
          "chin": "#efdcb8", "leg": "#ecd4a8", "pA": "#e8cc9c", "pB": "#ecd4a8", "pC": "#e6c896", "ear": "#c8a070"},
         {"name": "agouti", "body": "#7a6248", "front": "#7c644a", "head": "#76604a", "cheek": "#7e6650", "muzzle": "#8a725a", "belly": "#b09a7c",
          "chin": "#a8927a", "leg": "#6e5a46", "pA": "#7a6248", "pB": "#76604a", "pC": "#6e5842", "ear": "#4a3a2e", "foot": "#8a7060", "hand": "#8a7060"},
         {"name": "tricolour", "body": "#f2ede6", "head": "#1e1a18", "cheek": "#c8783a", "pA": "#1e1a18", "pB": "#c8783a", "pC": "#f2ede6"}]
# THE ABYSSINIAN: the rough coat in ROSETTES -- the trunk's surface lumped into whorled ridges (sculpt.js `lumps`)
ab = {"amp": 0.006, "size": 0.026}
variants = {"Abyssinian": {"colors": {"body": "#c88040", "front": "#c88040", "head": "#b87038", "cheek": "#c07840", "pA": "#3a2a20", "pB": "#f2ede6",
                                      "pC": "#c88040", "muzzle": "#c88040", "leg": "#b87038"},
                           "sculpt": {"shape": [{"id": "rump", "fleece": ab}, {"id": "loin", "fleece": ab}, {"id": "chest", "fleece": {"amp": 0.005, "size": 0.022}}]}}}
about = ("a GUINEA PIG (2026-11-21, code/tools/creaturegen/rework/small/guinea_pig.py, slib.py's quadruped template): 25 cm, a tailless "
         "brick of a rodent, the rump rounded off square; very short legs, four toes in front and three behind; a big blunt "
         "round-nosed head on no neck, large eyes, small thin drooping petal ears; patched coats -- tortoiseshell-and-white, "
         "Dutch, self cream, agouti, tricolour -- and the Abyssinian variant, its rough coat lumped into rosettes")
build_quad("guinea-pig", P, cols, extra, about, coats=coats, extra={"variants": variants}, mesh={"tris": [6400, 1600], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
if "--shot" in sys.argv: shot("guinea-pig")
