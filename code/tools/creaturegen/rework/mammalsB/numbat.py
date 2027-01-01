# THE NUMBAT (2026-12-19, rework/mammalsB/numbat.py, slib.py's quadruped template): the banded anteater of south-west
# Australia -- a slender, low marsupial 25 cm long, NOT a squirrel: a narrow body carried close to the ground on short
# legs with strong front claws; a small flat head drawn out to a long, POINTED, narrow snout; a BLACK EYE-STRIPE from the
# whisker pad through the eye to the base of the ear, edged white above and below; small upright pointed ears; the
# coat RED-BROWN on the head and shoulders, darkening to grizzled grey-black on the rear back, which carries 5-7 crisp
# WHITE BARS across it; cream beneath; a 16 cm BUSHY tail of long grizzled hairs, held out straight behind (or raised).
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.055, 0.066, 0.06, 0.042, 0.042], "front": [0.055, 0.062, 0.05, 0.036, 0.036],
    "hind": [-0.07, 0.044, 0.03, 0.016], "fore": [0.065, 0.042, 0.026, 0.015],
    "radii": [0.015, 0.008, 0.0056], "foot": [0.012, 0.0038, 0.007], "hfoot": 1.6, "fpaw": 1.0,
    "H": [0.125, 0.08], "N": [0.188, 0.066], "nr": 0.0038,
    "headForm": "rodent",
    "skull": [0.026, 0.02, 0.021], "snout": [0.013, 0.0062], "cheek": [0.016, 0.012, 0.013], "ckc": [0.006, -0.008, 0.01],
    "snA": [0.012, -0.004], "skc": [-0.004, 0.001],
    "eye": [0.139, 0.087, 0.0145, 0.0042], "sink": 0.55,
    "ear": {"rig": [0.112, 0.097, 0.012, 0.106, 0.116, 0.018, 0.008, 0.003], "L": 0.017, "W": 0.0085, "thick": 0.0008,
            "up": [-0.3, 0.9, 0.3], "off": [-0.001, -0.003, -0.002], "face": [0.9, 0.05, 0.42], "cup": 0.55, "tipness": 0.35},
    "whisk": {"len": [0.016, 0.024], "rows": 3, "per": 3, "r": 0.00025},
    "tl": 0.0, "tw": 0.002,
    "hair": 0.5, "kb": 0.55, "fleg": 1.1, "neckZ": 0.95,
    "tail": {"phi": 172, "turn": -14, "len": 0.15, "r": [0.009, 0.004], "pts": 12, "end": "", "up": 0.35},
    "ftoes": {"n": 4, "claw": "@claw", "clawL": 0.007}, "htoes": {"n": 4, "claw": "@claw", "clawL": 0.005},
    "trunk": [
        ell("rump", [-0.055, 0.066, 0], [0.062, 0.041, 0.041], "@rear", k=0.018, pat="agouti"),
        ell("loin", [0.0, 0.066, 0], [0.055, 0.038, 0.039], "@body", k=0.018, pat="agouti"),
        ell("chest", [0.055, 0.062, 0], [0.048, 0.035, 0.035], "@front", k=0.016),
        ell("belly", [0.0, 0.04, 0], [0.075, 0.017, 0.028], "@belly", k=0.01, kc=0.004),
    ],
    "drop": ("tail",),
    "set": {"neck": {"r": [0.03, 0.026, 0.026]}, "throat": {"r": [0.022, 0.013, 0.018]}},
}
cols = {"body": "#8a5a3c", "front": "#a8603a", "rear": "#4a4440", "head": "#a8643e", "cheek": "#b06c44", "belly": "#e2d6c0", "muzzle": "#a86a46",
        "pad": "#b88a6a", "chin": "#e6dccc", "nose": "#1a1414", "tooth": "#e8dcc0", "ear": "#9a5e3c", "earIn": "#c8a088", "leg": "#9a6444",
        "foot": "#6a4a36", "hand": "#6a4a36", "claw": "#1e1a18", "lid": "#1a1210", "eye": "#060404", "whisker": "#1e1a18",
        "bar": "#f2ece0", "stripe": "#141010", "edge": "#f0e6d8", "tail": "#5a524c", "tailTip": "#c8bcae", "tailD": "#2a2624"}
def extra(J, R, eyes):
    T = R["tail"]
    rad = lambda t: 0.0065 + 0.002 * min(1.0, t / 0.3) - 0.004 * max(0.0, (t - 0.8) / 0.2) ** 2
    tail = bushy_tail(T, rad, "@tail", n=8, hair=1, coat=1.0)
    out = tail
    # the DARK REAR BACK: grizzled grey-black from mid back over the rump, the red-brown fading into it
    out += [paint("rearDark", [-0.06, 0.09, 0], [0.075, 0.035, 0.05], "@rear", 0.012)]
    # the WHITE BARS across it: six, the front ones short, the rear ones longer; they run down the flanks
    for i, x in enumerate((-0.002, -0.022, -0.042, -0.062, -0.082, -0.1)):
        w = 0.0045 + 0.0005 * i; reach = 0.028 + 0.0025 * i
        out.append(paint(f"bar{i}", [x, 0.088, 0], [w, 0.045, reach + 0.012], "@bar", 0.0016, rot=[0, 0, 8 + 3 * i]))
    # the BLACK EYE-STRIPE from the whisker pad through the eye to the ear, white-edged above and below
    ex, ey, ez = eyes["at"]
    out += [paint("stripe", [ex - 0.002, ey + 0.0005, ez], [0.032, 0.0045, 0.009], "@stripe", 0.0012, bone="head", rot=[0, 0, -12], mirror=True),
            paint("edgeUp", [ex + 0.002, ey + 0.0072, ez - 0.001], [0.022, 0.0022, 0.008], "@edge", 0.0011, bone="head", rot=[0, 0, -12], mirror=True),
            paint("edgeDn", [ex + 0.004, ey - 0.0068, ez], [0.02, 0.002, 0.008], "@edge", 0.0011, bone="head", rot=[0, 0, -12], mirror=True)]
    return out
coats = [{"name": "red-brown"}, {"name": "red-brown"},
         {"name": "grey (paler, older)", "body": "#7a6656", "front": "#946048", "head": "#9a6a4e", "rear": "#5a5652", "tail": "#6a645e"},
         {"name": "young", "scale": 0.6, "body": "#94664a", "front": "#a86a46", "rear": "#5a524c"}]
about = ("a NUMBAT (2026-12-19, code/tools/creaturegen/rework/mammalsB/numbat.py, slib.py's quadruped template): 25 cm, a slender low "
         "marsupial on short legs with strong front claws; a small flat head and a long pointed narrow snout; a black eye-stripe "
         "from the whisker pad through the eye to the ear, white-edged above and below; small upright pointed ears; red-brown head "
         "and shoulders darkening to grizzled grey-black on the rear back, crossed by six white bars; cream beneath; a 15 cm bushy "
         "grizzled tail held out behind. Coats: red-brown, greyer, young")
# the TAIL'S FUR: long grizzled hairs on the slim core (bodymesh.js quills), standing out a little -- a bottle brush
coat = {"gap": 0.0022, "len": 0.016, "r": 0.0006, "sides": 3, "lean": 0.6, "vary": 0.35, "skirt": -1.1, "drop": 0, "face": 0.95, "rise": 0,
        "base": "@tailD", "tip": "@tailTip", "dark": 0, "hold": 0.5}
build_quad("numbat", P, cols, extra, about, coats=coats, extra={"shy": 8}, scx={"coat": coat},
           mesh={"tris": [5000, 1400], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
check("numbat")
if "--shot" in sys.argv: render("numbat")
