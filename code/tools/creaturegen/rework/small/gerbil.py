# THE MONGOLIAN GERBIL (2026-11-21, rework/small/gerbil.py): a desert jird -- 11 cm, a compact body on LONG narrow
# hind feet (it sits up on them), a fairly big head with large dark eyes and a short, softly pointed muzzle, small
# rounded ears; the TAIL as long as the body, furred all along (not a rat's naked one) and ending in a dark TUFT.
# Agouti golden-brown, every hair dark-tipped, the belly and chin pale. Coats: agouti, black, white (red eyes),
# argente (golden orange).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

def trad(t):   # the furred tail: tapering, then the tuft swelling over the last fifth
    base = 0.0036 * (1 - t) ** 0.6 + 0.0019
    return base + 0.0022 * max(0.0, (t - 0.78) / 0.22) ** 1.2 * (1 - 0.6 * max(0.0, (t - 0.95) / 0.05))
P = {
    "rear": [-0.02, 0.031, 0.031, 0.025, 0.024], "front": [0.015, 0.03, 0.025, 0.02, 0.019],
    "hind": [-0.028, 0.026, 0.016, 0.007], "fore": [0.02, 0.025, 0.012, 0.006],
    # (2026-12-19 motion review: the hind foot shorter, broader, thicker -- a flat plank under the belly that read as a ski)
    "radii": [0.0085, 0.0042, 0.0028], "foot": [0.0068, 0.003, 0.0036], "hfoot": 2.1, "hfootW": 0.9, "fpaw": 0.8, "fleg": 1.15,
    "H": [0.042, 0.041], "N": [0.068, 0.0345], "nr": 0.0022,
    "skull": [0.0175, 0.0145, 0.014], "snout": [0.0105, 0.0042], "cheek": [0.011, 0.0095, 0.0085],
    "eye": [0.0545, 0.0445, 0.0099, 0.0035], "sink": 0.5,
    "ear": {"rig": [0.035, 0.053, 0.0098, 0.032, 0.061, 0.014, 0.005, 0.002], "L": 0.0088, "W": 0.0058, "thick": 0.0006,
            "off": [-0.001, -0.002, -0.0015], "face": [0.85, 0.05, 0.52], "cup": 0.6},
    "tail": {"phi": 186, "turn": 22, "len": 0.1, "r": [0.0036, 0.0019], "rad": trad, "pts": 22, "end": "point",
             "bands": [[0.55, 0.78, "@tailD"], [0.78, 1.0, "@tuft"]]},
    "whisk": {"len": [0.016, 0.026], "rows": 4, "per": 4},
    "tl": 0.0025, "tw": 0.0024,
    "hair": 0.4,
    "trunk": [
        ell("rump", [-0.02, 0.032, 0], [0.032, 0.026, 0.025], "@body", k=0.012, pat="agouti"),
        ell("loin", [-0.002, 0.034, 0], [0.027, 0.023, 0.022], "@body", k=0.012, pat="agouti"),
        ell("chest", [0.016, 0.03, 0], [0.023, 0.021, 0.019], "@front", k=0.01, pat="agouti"),
        ell("belly", [-0.004, 0.017, 0], [0.032, 0.012, 0.018], "@belly", k=0.007, kc=0.003),
    ],
    "set": {"neck": {"pat": "agouti"}, "skull": {"pat": "agouti"}, "thigh": {"pat": "agouti", "r": [0.0075, 0.012, 0.009]}},
}
cols = {"body": "#a88458", "front": "#ab885c", "head": "#a6845a", "cheek": "#c4a478", "belly": "#efe8dc", "muzzle": "#b8966a", "pad": "#d8c4a8",
        "chin": "#f0eae0", "nose": "#c89088", "tooth": "#e0b868", "ear": "#9a7a56", "earIn": "#c8a088", "leg": "#a88a64", "foot": "#efe4d6",
        "hand": "#efe4d6", "tail": "#a08058", "tailD": "#6e543a", "tuft": "#2e241c", "lid": "#2a1c12", "eye": "#0a0606", "whisker": "#2e2620", "ring": "#dccbb0"}
def extra(J, R, eyes):
    e = eyes["at"]
    return [paint("eyeRing", e, [0.0055, 0.005, 0.004], "@ring", 0.0012, bone="head", mirror=True)]
coats = [{"name": "agouti"}, {"name": "agouti"},
         {"name": "black", "body": "#2a2624", "front": "#2c2826", "head": "#2a2624", "cheek": "#34302e", "muzzle": "#34302e", "belly": "#3a3634", "chin": "#4a4644",
          "tail": "#2a2624", "tailD": "#222", "ring": "#2a2624", "ear": "#2a2624", "foot": "#4a4442", "hand": "#4a4442"},
         {"name": "white", "body": "#f2eee8", "front": "#f2eee8", "head": "#f2eee8", "cheek": "#f4f0ea", "muzzle": "#f2eee8", "tail": "#eeeae4", "tailD": "#e8e4de",
          "tuft": "#e0dcd6", "ring": "#f2eee8", "ear": "#e8d8d4", "eye": "#8a1010", "whisker": "#f0ece8"},
         {"name": "argente", "body": "#d09a5c", "front": "#d29e60", "head": "#ce985a", "cheek": "#dcb07a", "muzzle": "#d8a86e", "tail": "#c89458", "tailD": "#b07c48",
          "tuft": "#8a5e38", "ear": "#c08c58", "eye": "#6a1a14"}]
about = ("a MONGOLIAN GERBIL (2026-11-21, code/tools/creaturegen/rework/small/gerbil.py, slib.py's quadruped template): 11 cm, compact, on "
         "long narrow hind feet, a fairly big head with large dark eyes in a pale ring, a short softly pointed muzzle, small rounded "
         "ears; the tail as long as the body and furred all along, darkening to a black tuft at its end; agouti golden-brown over a "
         "pale belly. Coats: agouti, black, white (red-eyed), argente")
build_quad("gerbil", P, cols, extra, about, coats=coats, scx={"patScale": 0.07})
if "--shot" in sys.argv: shot("gerbil")
