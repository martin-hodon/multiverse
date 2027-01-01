# THE EDIBLE DORMOUSE (2026-11-21, rework/small/dormouse.py; Glis glis): a small squirrel-like tree sleeper -- 15 cm,
# soft and plump, a short rounded face with a pink-grey nose and long whiskers, BIG black eyes each in a DARK RING,
# thin rounded ears, pale grasping hands, and a long BUSHY tail (13 cm), fuller toward its end, carried out behind --
# no squirrel's plume curled over the back. Ash grey above, white beneath. Coats: edible dormouse, the hazel dormouse
# (much smaller, golden orange), the garden dormouse (a black mask, a black-and-white tail tip).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

def trad(t):   # bushy: thin at the root, fuller and fuller, rounded at the end
    return 0.0055 + 0.0062 * min(1.0, t / 0.55) ** 0.8 - 0.004 * max(0.0, (t - 0.9) / 0.1) ** 2
P = {
    "rear": [-0.03, 0.043, 0.043, 0.033, 0.033], "front": [0.021, 0.041, 0.034, 0.027, 0.027],
    "hind": [-0.042, 0.035, 0.022, 0.012], "fore": [0.03, 0.033, 0.017, 0.01],
    "radii": [0.011, 0.0058, 0.004], "foot": [0.009, 0.0034, 0.0055], "hfoot": 2.0, "fpaw": 0.95,
    "H": [0.059, 0.054], "N": [0.0885, 0.0465], "nr": 0.0031,
    "skull": [0.0225, 0.0195, 0.0185], "snout": [0.0138, 0.0056], "cheek": [0.014, 0.012, 0.011],
    "eye": [0.0735, 0.059, 0.0128, 0.0047], "sink": 0.45, "socket": 1.08,
    "ear": {"rig": [0.051, 0.071, 0.0135, 0.049, 0.081, 0.019, 0.007, 0.003], "L": 0.0125, "W": 0.0095, "thick": 0.0007,
            "off": [-0.001, -0.0028, -0.002], "face": [0.85, 0.08, 0.52], "cup": 0.6},
    "tail": {"phi": 176, "turn": 24, "len": 0.13, "r": [0.0055, 0.006], "rad": trad, "pts": 20, "end": "", "x": {"hair": 1}},
    "whisk": {"len": [0.03, 0.045], "rows": 4, "per": 4, "r": 0.0003},
    "tl": 0.003, "tw": 0.003,
    "hair": 0.6,
    "trunk": [
        ell("rump", [-0.029, 0.044, 0], [0.044, 0.034, 0.034], "@body", k=0.016),
        ell("loin", [-0.004, 0.046, 0], [0.036, 0.031, 0.031], "@body", k=0.016),
        ell("chest", [0.022, 0.042, 0], [0.031, 0.026, 0.026], "@front", k=0.014),
        ell("belly", [-0.004, 0.022, 0], [0.042, 0.015, 0.024], "@belly", k=0.009, kc=0.0035),
    ],
    "drop": ("tail",),
}
cols = {"body": "#8a8680", "front": "#8c8882", "head": "#8a8680", "cheek": "#a09c96", "belly": "#efece6", "muzzle": "#96928c", "pad": "#c4bab4",
        "chin": "#f0ede8", "nose": "#b8908c", "tooth": "#e0b870", "ear": "#7e7672", "earIn": "#b8a09c", "leg": "#8e8a84", "foot": "#d8ccc4",
        "hand": "#d8ccc4", "tail": "#86827c", "tailTip": "#a8a49e", "ring": "#2e2a28", "lid": "#1a1614", "eye": "#060404", "whisker": "#2a2624",
        "mask": "#86827c", "tip": "#86827c", "tipW": "#86827c"}
def extra(J, R, eyes):
    e = eyes["at"]; T = R["tail"]; pts = tail_pts(T, 10, lambda t: 0)
    core = lambda t: trad(t) * 0.55
    return bushy_tail(T, core, "@tail", coat=1.0, hair=1) + [
        paint("eyeRing", add(e, [-0.0005, 0, 0]), [0.0098, 0.0078, 0.007], "@ring", 0.0016, bone="head", mirror=True, rot=[0, 0, -10]),
        # the garden dormouse's black mask, from the eye back past the ear (the coat's own colour in the others)
        paint("mask", add(e, [-0.012, 0.001, 0.004]), [0.014, 0.0055, 0.008], "@mask", 0.002, bone="head", mirror=True, rot=[0, 0, -5]),
        paint("tipB", add(pts[8][:3], [0, 0, 0]), [0.012, 0.012, 0.012], "@tip", 0.003, bone=tail_bones(T)[-1]),
        paint("tipW", add(pts[10][:3], [0, 0, 0]), [0.008, 0.012, 0.012], "@tipW", 0.003, bone=tail_bones(T)[-1]),
    ]
coats = [{"name": "edible dormouse"}, {"name": "edible dormouse"},
         {"name": "hazel dormouse", "scale": 0.55, "body": "#c8843e", "front": "#ca8842", "head": "#c6823c", "cheek": "#d49c5c", "muzzle": "#cc9050", "belly": "#ecd8b4",
          "chin": "#efe0c4", "tail": "#c07c3a", "ear": "#b47a44", "ring": "#c8843e", "mask": "#c6823c", "tip": "#c07c3a", "tipW": "#c07c3a", "leg": "#c8843e", "foot": "#e0c4a4", "hand": "#e0c4a4"},
         {"name": "garden dormouse", "scale": 0.85, "body": "#9a7c64", "front": "#9c7e66", "head": "#988068", "cheek": "#c4b4a4", "muzzle": "#b4a494", "belly": "#f0ece4",
          "tail": "#8a7260", "ear": "#a08068", "mask": "#1a1614", "ring": "#1a1614", "tip": "#1a1614", "tipW": "#f0ece4"}]
about = ("an EDIBLE DORMOUSE (2026-11-21, code/tools/creaturegen/rework/small/dormouse.py, slib.py's quadruped template): 15 cm, soft and "
         "plump, a short rounded face with a pink-grey nose and long dark whiskers, big black eyes each in a dark ring, thin rounded "
         "ears, pale hands; a long bushy tail fuller toward its end, carried out behind; ash grey over white. Coats: edible, hazel "
         "(0.55x, golden orange), garden dormouse (a black mask, the tail tipped black and white)")
# THE TAIL'S FUR: a coat of fine hairs sown on the slim tail core only (bodymesh.js quills), lying back along it
coat = {"gap": 0.0013, "len": 0.0105, "r": 0.00045, "sides": 3, "lean": 0.82, "vary": 0.25, "skirt": -1.1, "drop": 0, "face": 0.95, "rise": 0,
        "base": "@tail", "tip": "@tailTip", "dark": 0, "hold": 0.5}
build_quad("dormouse", P, cols, extra, about, coats=coats, scx={"coat": coat})
if "--shot" in sys.argv: shot("dormouse")
