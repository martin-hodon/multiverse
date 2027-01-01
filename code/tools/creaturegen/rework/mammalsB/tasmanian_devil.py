# THE TASMANIAN DEVIL (2026-12-19, rework/mammalsB/tasmanian_devil.py, slib.py's quadruped template): a stocky BLACK
# marsupial the size of a small dog -- 62 cm of body, 30 cm at the shoulder, the forelegs a little longer than the
# hind so the back slopes down to the rump; a HUGE broad head for its body, the jaws' muscles bulging the cheeks, a
# broad blunt muzzle with a dark nose and long whiskers; small black eyes; ROUNDED ears standing out to the sides,
# PINK-EDGED and pink inside (they flush red when it is upset); a crescent WHITE CHEST BLAZE (often also a white bar over
# the rump); a THICK tail (25 cm) where it stores its fat, carried low. Coats: blazed, blazed with a rump bar, all black,
# young.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.15, 0.19, 0.15, 0.115, 0.12], "front": [0.11, 0.225, 0.14, 0.13, 0.125],
    "hind": [-0.17, 0.14, 0.09, 0.065], "fore": [0.15, 0.17, 0.085, 0.075],
    "radii": [0.055, 0.03, 0.021], "foot": [0.034, 0.012, 0.024], "hfoot": 1.7, "fpaw": 1.0,
    "H": [0.315, 0.285], "N": [0.462, 0.238], "nr": 0.018,
    "headForm": "canid",
    "skull": [0.092, 0.08, 0.088], "snout": [0.06, 0.036], "cheek": [0.07, 0.06, 0.06], "ckc": [0.03, -0.03, 0.05],
    "snA": [0.03, -0.012], "skc": [-0.008, 0.004],
    "eye": [0.37, 0.305, 0.052, 0.0095], "sink": 0.55,
    "ear": {"rig": [0.29, 0.355, 0.06, 0.275, 0.4, 0.095, 0.025, 0.008], "L": 0.05, "W": 0.034, "thick": 0.0022,
            "up": [-0.25, 0.75, 0.62], "off": [-0.003, -0.01, -0.006], "face": [0.72, 0.08, 0.69], "cup": 0.6, "tipness": 1.0},
    "whisk": {"len": [0.07, 0.1], "rows": 4, "per": 3, "r": 0.0008},
    "tl": 0.0, "tw": 0.008,
    "hair": 0.85, "kb": 0.5, "fleg": 1.3, "thigh": 1.15, "neckZ": 1.15,
    "tail": {"phi": 192, "turn": 8, "len": 0.23, "r": [0.046, 0.03], "pts": 12, "pow": 0.6, "end": "", "up": 0.15, "sway": 10, "speed": 0.6, "x": {"hair": 0.9}},
    "ftoes": {"n": 5, "claw": "@claw", "clawL": 0.012}, "htoes": {"n": 4, "claw": "@claw", "clawL": 0.01},
    "trunk": [
        ell("rump", [-0.15, 0.19, 0], [0.15, 0.115, 0.118], "@body", k=0.05),
        ell("loin", [-0.02, 0.21, 0], [0.13, 0.12, 0.12], "@body", k=0.05),
        ell("chest", [0.11, 0.225, 0], [0.135, 0.13, 0.125], "@front", k=0.045),
        ell("belly", [-0.03, 0.14, 0], [0.17, 0.06, 0.09], "@belly", k=0.035, kc=0.015),
    ],
    "set": {"neck": {"r": [0.1, 0.1, 0.105], "k": 0.07, "hair": 0}, "arm": {"k": 0.055}, "throat": {"r": [0.075, 0.055, 0.075]},
            "ear": {"rim": 0.003, "rimColor": "@earRim"}, "noseTip": {"r": [0.013, 0.015, 0.02]}},
}
cols = {"body": "#1a1816", "front": "#1c1a18", "head": "#1e1b19", "cheek": "#201d1a", "belly": "#1e1c1a", "muzzle": "#241f1c", "pad": "#2a2220",
        "chin": "#221e1c", "nose": "#2a1a1c", "tooth": "#ece4d0", "ear": "#2a2220", "earIn": "#c88888", "earRim": "#d89090", "leg": "#161412",
        "foot": "#161412", "hand": "#161412", "claw": "#3a3430", "lid": "#100c0a", "eye": "#060404", "whisker": "#0e0c0c",
        "tail": "#1a1816", "blaze": "#f0ece4", "rumpBar": "#1a1816", "lip": "#b07878"}
def extra(J, R, eyes):
    N = P["N"]
    return [
        # the WHITE CHEST BLAZE: a crescent across the chest under the throat, up toward the shoulders
        paint("blaze", [0.25, 0.175, 0], [0.028, 0.026, 0.06], "@blaze", 0.004),
    ] + [paint(f"blaze{i}", c, [0.026, 0.028, 0.034], "@blaze", 0.004, rot=[0, 0, -30], mirror=True)
         for i, c in enumerate(([0.247, 0.172, 0.045], [0.238, 0.186, 0.08]))] + [
        # the rump bar (white in the "rump bar" coat)
        paint("rumpBar", [-0.2, 0.3, 0], [0.03, 0.05, 0.13], "@rumpBar", 0.01, rot=[0, 0, 15]),
        # the bare pinkish lips and the jaw muscles (a heavy cheek bulge behind the mouth's corner)
        ell("nosePad", [N[0] + 0.01, N[1] + 0.004, 0], [0.012, 0.014, 0.019], "@nose", k=0.004, kc=0.002, bone="head", wet=0.3),
        paint("lipPink", [N[0] - 0.03, N[1] - 0.034, 0.026], [0.026, 0.0045, 0.01], "@lip", 0.003, bone="head", rot=[0, 0, 8], mirror=True),
        ell("masseter", [0.355, 0.245, 0.058], [0.04, 0.035, 0.03], "@cheek", k=0.02, bone="head", mirror=True, rot=[0, 0, -15]),
    ]
coats = [{"name": "blazed"}, {"name": "blazed"},
         {"name": "rump bar", "rumpBar": "#f0ece4"},
         {"name": "all black", "blaze": "#1c1a18"},
         {"name": "young", "scale": 0.55, "earIn": "#d8a0a0"}]
about = ("a TASMANIAN DEVIL (2026-12-19, code/tools/creaturegen/rework/mammalsB/tasmanian_devil.py, slib.py's quadruped template): 62 cm "
         "of body, 30 cm at the shoulder; a stocky black marsupial, the forelegs a little longer so the back slopes to the rump; a "
         "huge broad head, the jaw muscles bulging the cheeks, a broad blunt muzzle, pinkish lips, long whiskers, small black eyes; "
         "rounded ears standing out to the sides, pink-edged and pink inside; a crescent white chest blaze; a thick fat-store tail "
         "(25 cm) carried low. Coats: blazed, rump bar, all black, young")
build_quad("tasmanian-devil", P, cols, extra, about, coats=coats, extra={"shy": 4},
           mesh={"tris": [6000, 1600], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
check("tasmanian-devil")
if "--shot" in sys.argv: render("tasmanian-devil")
