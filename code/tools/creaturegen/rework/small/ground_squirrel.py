# THE EUROPEAN GROUND SQUIRREL / SOUSLIK (2026-11-21, rework/small/ground_squirrel.py): a squirrel of the steppe
# burrows, not the trees -- 20 cm, a slim cylinder of a body on short legs, the head round with BIG dark eyes in a pale
# ring set high, the EARS reduced to low rims in the fur (no tufts, no tall ears), a short muzzle with a dark nose; the
# TAIL short (6 cm) and thin, flattened, its hairs dark-tipped with a pale fringe -- no plume. Sandy grey-brown finely
# dappled paler over the back, the belly and throat buff-white. Coats: the souslik, Richardson's (plain buff), the
# spotted souslik (bold pale spots).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *
import random

P = {
    "rear": [-0.04, 0.05, 0.055, 0.035, 0.035], "front": [0.034, 0.048, 0.046, 0.03, 0.03],
    "hind": [-0.054, 0.04, 0.025, 0.013], "fore": [0.044, 0.038, 0.02, 0.012],
    # (2026-12-19 motion review: the hind foot shorter, broader, thicker -- a flat plank under the belly that read as a ski)
    "radii": [0.013, 0.0068, 0.0048], "foot": [0.011, 0.0038, 0.0062], "hfoot": 1.8, "hfootW": 0.95, "fpaw": 0.9,
    "H": [0.09, 0.064], "N": [0.1235, 0.0555], "nr": 0.0034,
    "skull": [0.0265, 0.0215, 0.021], "snout": [0.016, 0.0068], "cheek": [0.015, 0.0125, 0.0125],
    "eye": [0.1045, 0.0715, 0.0158, 0.0058], "sink": 0.5,
    "ear": {"rig": [0.08, 0.083, 0.0165, 0.078, 0.089, 0.02, 0.005, 0.003], "L": 0.0055, "W": 0.0068, "thick": 0.0008,
            "off": [-0.001, -0.0025, -0.0015], "face": [0.8, 0.1, 0.6], "cup": 0.45, "tipness": 0.8},
    "tail": {"phi": 188, "turn": 22, "len": 0.065, "r": [0.0065, 0.0055], "pts": 12, "end": ""},
    "whisk": {"len": [0.02, 0.034], "rows": 4, "per": 4},
    "tl": 0.0034, "tw": 0.0034,
    "hair": 0.4,
    "trunk": [
        ell("rump", [-0.04, 0.051, 0], [0.056, 0.036, 0.036], "@body", k=0.016, pat="agouti"),
        ell("loin", [-0.003, 0.053, 0], [0.045, 0.032, 0.032], "@body", k=0.016, pat="agouti"),
        ell("chest", [0.036, 0.049, 0], [0.04, 0.029, 0.029], "@front", k=0.014, pat="agouti"),
        ell("belly", [-0.004, 0.031, 0], [0.058, 0.014, 0.024], "@belly", k=0.009, kc=0.0035),
    ],
    "drop": ("tail",),
    "set": {"neck": {"pat": "agouti"}, "skull": {"pat": "agouti"}, "thigh": {"pat": "agouti"}},
}
cols = {"body": "#9c8668", "front": "#9e886a", "head": "#9a8466", "cheek": "#b4a284", "belly": "#e6dcc8", "muzzle": "#a8916e", "pad": "#c8b898",
        "chin": "#ece4d4", "nose": "#4a3a32", "tooth": "#e0b060", "ear": "#8e7a5e", "earIn": "#b8a080", "leg": "#a89474", "foot": "#c8b496",
        "hand": "#c8b496", "tail": "#8a7458", "tailT": "#3e3228", "fringe": "#d8ccb4", "lid": "#2a1e16", "eye": "#0a0606", "whisker": "#2e2620",
        "ring": "#e4dac6", "spot": "#c4b498"}
def extra(J, R, eyes):
    T = R["tail"]; e = eyes["at"]
    rad = lambda t: 0.0062 - 0.0012 * t
    tail = bushy_tail(T, rad, "@tail", fleece={"amp": 0.0012, "size": 0.004}, n=8, hair=1)
    for s in tail: s["pts"] = [p[:4] + [0.55] for p in s["pts"]]   # (flattened: wider than deep)
    tp = tail_pts(T, 10, lambda t: 0)
    marks = [paint("eyeRing", e, [0.0085, 0.0078, 0.006], "@ring", 0.0015, bone="head", mirror=True),
             paint("tailBand", add(tp[8][:3], [0, 0, 0]), [0.008, 0.012, 0.014], "@tailT", 0.002, bone=tail_bones(T)[-1]),
             paint("tailTip", add(tp[10][:3], [-0.002, 0, 0]), [0.006, 0.012, 0.014], "@fringe", 0.002, bone=tail_bones(T)[-1])]
    # the DAPPLES: small pale spots scattered over the back (seeded: the same each run)
    rnd = random.Random(5)
    for i in range(26):
        x = rnd.uniform(-0.085, 0.055); side = rnd.uniform(-1, 1)
        y = 0.05 + 0.034 * (1 - side * side) ** 0.5 * 0.98; z = 0.034 * side
        marks.append(paint(f"spot{i}", [x, y, z], [0.0042, 0.0028, 0.0042], "@spot", 0.0012))
    return tail + marks
coats = [{"name": "souslik"}, {"name": "souslik"},
         {"name": "Richardson's", "body": "#b09a78", "front": "#b29c7a", "head": "#ae9876", "muzzle": "#b8a07c", "spot": "#b09a78", "tail": "#9a8462", "belly": "#e8dcc4"},
         {"name": "spotted souslik", "body": "#7e6a52", "front": "#806c54", "head": "#7c6850", "muzzle": "#8a7458", "spot": "#e0d4bc", "tail": "#6e5c46"}]
about = ("a EUROPEAN GROUND SQUIRREL / souslik (2026-11-21, code/tools/creaturegen/rework/small/ground_squirrel.py, slib.py's quadruped "
         "template): 20 cm, a slim burrower on short legs, a round head with big dark eyes in a pale ring set high, the ears only low "
         "rims in the fur, a short muzzle and dark nose; a short (6 cm) thin flattened tail, dark-banded with a pale fringe at the "
         "end; sandy grey-brown agouti dappled with small pale spots, the belly buff-white. Coats: souslik, Richardson's, spotted souslik")
build_quad("ground-squirrel", P, cols, extra, about, coats=coats, scx={"patScale": 0.1})
if "--shot" in sys.argv: shot("ground-squirrel")
