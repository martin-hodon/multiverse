# THE SEA OTTER (2026-12-19, rework/mammalsB/sea_otter.py, slib.py's quadruped template): the North Pacific's otter --
# NOT the slim river otter: a HEAVY, thick-set body 1.2 m long and up to 40 kg in the densest fur of any animal, dark
# brown; a ROUND, blunt, PALE grizzled head (the old ones near white-headed) with a broad short muzzle, a broad black
# nose, a mass of long pale whiskers, small dark eyes and tiny ears; a thick neck; short forelegs ending in round mitten
# paws; the HIND FEET broad WEBBED FLIPPERS, long and flattened; a short (30 cm) thick tail FLATTENED top to bottom.
# It lives floating on its back; on land (as here) it humps along low on all fours, the flippers splayed behind it.
# Coats: dark brown (pale head), old (white-headed and grizzled), dark (young adult, the head little paler), pup.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.2, 0.205, 0.26, 0.155, 0.165], "front": [0.16, 0.17, 0.2, 0.135, 0.14],
    "hind": [-0.25, 0.12, 0.115, 0.055], "fore": [0.2, 0.105, 0.09, 0.045],
    "radii": [0.06, 0.034, 0.024], "foot": [0.032, 0.011, 0.028], "hfoot": 4.2, "fpaw": 1.0, "hfootW": 1.55,
    "H": [0.41, 0.235], "N": [0.51, 0.205], "nr": 0.016,
    "headForm": "rodent",
    "skull": [0.092, 0.08, 0.088], "snout": [0.058, 0.046], "cheek": [0.06, 0.054, 0.056], "ckc": [0.03, -0.03, 0.05],
    "snA": [0.03, -0.012], "skc": [-0.01, 0.004],
    "eye": [0.462, 0.257, 0.058, 0.0085], "sink": 0.55,
    "ear": {"rig": [0.375, 0.29, 0.07, 0.365, 0.31, 0.085, 0.012, 0.006], "L": 0.022, "W": 0.018, "thick": 0.0022,
            "up": [-0.4, 0.55, 0.75], "off": [-0.004, -0.004, -0.004], "face": [0.9, 0.0, 0.4], "cup": 0.4, "tipness": 1.0},
    "whisk": {"len": [0.07, 0.1], "rows": 5, "per": 4, "r": 0.0009},
    "tl": 0.0, "tw": 0.008,
    "hair": 0.4, "kb": 0.55, "fleg": 1.2, "thigh": 1.1, "neckZ": 1.35,
    "tail": {"phi": 190, "turn": 8, "len": 0.3, "r": [0.068, 0.05], "pts": 12, "pow": 1.0, "end": "", "up": 0.0, "sway": 8, "speed": 0.4,
             "x": {"aspect": 0.45, "hair": 0.4}},
    "ftoes": {"n": 0}, "htoes": {"n": 5, "L": 0.05, "r": 0.0065, "color": "@foot"},
    "trunk": [
        ell("rump", [-0.2, 0.205, 0], [0.26, 0.155, 0.165], "@body", k=0.06),
        ell("loin", [-0.02, 0.2, 0], [0.2, 0.155, 0.165], "@body", k=0.06),
        ell("chest", [0.16, 0.175, 0], [0.19, 0.135, 0.14], "@front", k=0.05),
        ell("belly", [-0.03, 0.1, 0], [0.28, 0.07, 0.12], "@belly", k=0.045, kc=0.02),
    ],
    "set": {"neck": {"r": [0.095, 0.095, 0.108], "hair": 0}, "throat": {"r": [0.08, 0.055, 0.085]}, "noseTip": {"r": [0.016, 0.017, 0.026], "wet": 0.4},
            "whiskerPad": {"r": [0.04, 0.036, 0.04]}, "arm": {"k": 0.06}},
}
cols = {"body": "#3e2c20", "front": "#43301f", "head": "#b4a48c", "cheek": "#c4b49c", "belly": "#3a2a1e", "muzzle": "#c8b8a0", "pad": "#d0c2aa",
        "chin": "#c0b098", "nose": "#141010", "tooth": "#ece4d0", "ear": "#5a4838", "earIn": "#3a2c22", "leg": "#34261c", "foot": "#2e221a",
        "hand": "#2e221a", "lid": "#1a1210", "eye": "#060404", "whisker": "#ece6da", "tail": "#34261c", "neckC": "#7a6650"}
def extra(J, R, eyes):
    Q = J["footHL"]; ft = P["foot"]; hl = P["hfoot"] * ft[0]
    tx = Q[0] + hl * 1.05 - ft[0] * 0.5
    return [
        # the WEB between the hind toes: a flat paddle as wide as the toes' spread
        ell("web", [tx + 0.022, ft[1] * 0.7, Q[2] + 0.008], [0.034, 0.007, 0.056], "@foot", k=0.008, kc=0.003, bone="footHL", mirror=True),
        # the pale head grading down the neck into the dark body
        paint("neckPale", [0.335, 0.25, 0], [0.05, 0.11, 0.115], "@neckC", 0.035, bone="neck"),
        # a broad flat black nose pad
        ell("nosePad", [0.532, 0.214, 0], [0.013, 0.019, 0.03], "@nose", k=0.004, kc=0.002, bone="head", wet=0.4),
    ]
coats = [{"name": "dark brown, pale head"}, {"name": "dark brown, pale head"},
         {"name": "old (white-headed)", "head": "#e4dccc", "cheek": "#ece4d6", "muzzle": "#ece6da", "pad": "#f0e8dc", "chin": "#e8e0d0", "neckC": "#b8a890",
          "body": "#4a3a2e", "front": "#5a4a3c"},
         {"name": "dark", "head": "#6a5848", "cheek": "#7a6856", "muzzle": "#8a7864", "pad": "#9a8874", "chin": "#7a6856", "neckC": "#4a3a2c"},
         {"name": "pup", "scale": 0.45, "body": "#7a6450", "front": "#7e6854", "head": "#b8a68c", "leg": "#6a5644", "tail": "#6a5644", "belly": "#7a6450"}]
about = ("a SEA OTTER (2026-12-19, code/tools/creaturegen/rework/mammalsB/sea_otter.py, slib.py's quadruped template): 1.2 m, a heavy "
         "thick-set body in dense dark brown fur; a round blunt pale grizzled head, broad short muzzle, broad black nose, long pale "
         "whiskers, small eyes and tiny ears; a thick neck; short forelegs with round mitten paws; the hind feet long broad webbed "
         "flippers; a short thick tail flattened top to bottom (a sweep, aspect .42). Standing as on land, humped low on all fours "
         "(it floats on its back at sea). Coats: dark brown with pale head, old (white-headed), dark, pup")
build_quad("sea-otter", P, cols, extra, about, coats=coats, extra={"shy": 4, "flex": 8, "flexPh": 2.5},
           mesh={"tris": [6000, 1600], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
check("sea-otter")
if "--shot" in sys.argv: render("sea-otter")
