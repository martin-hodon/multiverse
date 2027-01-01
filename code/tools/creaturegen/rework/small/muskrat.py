# THE MUSKRAT (2026-11-21, rework/small/muskrat.py): a giant water VOLE, not a little beaver -- 30 cm, round and
# dense-furred, the blunt vole head with small eyes and the ears sunk in the fur; short legs, small hands, and big
# hind feet fringed for swimming; the TAIL nearly as long as the body, nearly naked and scaly, black, FLATTENED
# FROM SIDE TO SIDE (tall and thin -- the beaver's is flat the other way), its root round. Rich glossy brown, paler and
# greyer beneath. Coats: brown, dark (almost black), pale cinnamon.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.07, 0.085, 0.1, 0.075, 0.078], "front": [0.058, 0.079, 0.08, 0.063, 0.066],
    "hind": [-0.09, 0.058, 0.055, 0.02], "fore": [0.075, 0.054, 0.045, 0.016],
    "radii": [0.022, 0.012, 0.0085], "foot": [0.022, 0.0065, 0.013], "hfoot": 2.2, "hfootW": 0.95, "fpaw": 0.75,
    "H": [0.148, 0.103], "N": [0.2055, 0.088], "nr": 0.0062,
    "skull": [0.043, 0.035, 0.036], "snout": [0.029, 0.0125], "cheek": [0.028, 0.024, 0.022],
    "eye": [0.173, 0.114, 0.0268, 0.0055], "sink": 0.55,
    "ear": {"rig": [0.135, 0.135, 0.032, 0.132, 0.145, 0.04, 0.01, 0.006], "L": 0.009, "W": 0.011, "thick": 0.0012,
            "off": [-0.002, -0.004, -0.004], "face": [0.8, 0.1, 0.6], "cup": 0.45},
    "tail": {"phi": 190, "turn": 10, "len": 0.25, "r": [0.012, 0.0035], "pow": 1.4, "pts": 24, "end": "point", "lead": 0.03,
             "x": {"aspect": 2.4, "pat": 17, "frame": {"o": "$tail", "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.012}}},
    "whisk": {"len": [0.035, 0.055], "rows": 4, "per": 4, "r": 0.0005},
    "tl": 0.009, "tw": 0.008,
    "hair": 0.6,
    "htoes": {"n": 5, "L": 0.016, "r": 0.0028},
    "trunk": [
        ell("rump", [-0.07, 0.087, 0], [0.102, 0.076, 0.08], "@body", k=0.03),
        ell("loin", [-0.006, 0.092, 0], [0.08, 0.072, 0.076], "@body", k=0.03),
        ell("chest", [0.06, 0.08, 0], [0.072, 0.062, 0.065], "@front", k=0.026),
        ell("belly", [-0.006, 0.048, 0], [0.1, 0.028, 0.055], "@belly", k=0.018, kc=0.007),
    ],
}
cols = {"body": "#5a4030", "front": "#5c4232", "head": "#58402f", "cheek": "#644a38", "belly": "#8e7a68", "muzzle": "#5e4636", "pad": "#6e5646",
        "chin": "#9a8878", "nose": "#2a2220", "tooth": "#e0a050", "ear": "#4a3428", "earIn": "#6a5040", "leg": "#4e3a2c", "foot": "#3a302a",
        "hand": "#3a302a", "tail": "#2a2624", "lid": "#1a1410", "eye": "#0a0606", "whisker": "#2a2420", "fringe": "#8a7a6a"}
def extra(J, R, eyes):
    Q = J["footHL"]
    # the swimming FRINGE of stiff hairs along each side of the hind foot, the web between the toes
    return [ell("fringe", [Q[0] + 0.022, 0.004, Q[2] + 0.012], [0.028, 0.0028, 0.004], "@fringe", k=0.002, kc=0.001, bone="footHL", mirror=True),
            ell("web", [Q[0] + 0.03, 0.0045, Q[2]], [0.02, 0.0022, 0.014], "@foot", k=0.003, bone="footHL", mirror=True)]
coats = [{"name": "brown"}, {"name": "brown"},
         {"name": "dark", "body": "#2e2420", "front": "#302622", "head": "#2e2420", "cheek": "#3a2e28", "muzzle": "#3a2e28", "belly": "#5a4e46", "chin": "#6a5e56"},
         {"name": "cinnamon", "body": "#8a6040", "front": "#8c6242", "head": "#866040", "cheek": "#946a4a", "muzzle": "#8e6648", "belly": "#b49a80", "chin": "#bca690"}]
about = ("a MUSKRAT (2026-11-21, code/tools/creaturegen/rework/small/muskrat.py, slib.py's quadruped template): 30 cm, a giant water vole "
         "-- round and dense-furred, a blunt head with small eyes and the ears sunk in the fur, short legs, small hands, big hind "
         "feet fringed and webbed for swimming; the tail nearly as long as the body, nearly naked, scaly and black, flattened from "
         "side to side (a sweep of aspect 2.4). Rich brown, paler and greyer beneath. Coats: brown, dark, cinnamon")
build_quad("muskrat", P, cols, extra, about, coats=coats, extra={"shore": True})
if "--shot" in sys.argv: shot("muskrat")
