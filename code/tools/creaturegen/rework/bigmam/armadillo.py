# THE NINE-BANDED ARMADILLO (2026-11-21, rework/bigmam/armadillo.py): 75 cm nose to tail tip (40 cm head and body, a
# 35 cm tail), 18 cm at the top of the shell. What makes it the armadillo: a high, rounded CARAPACE over the whole back
# coming down low over the flanks so the short legs barely show -- a solid SCAPULAR SHIELD over the shoulders, a solid
# PELVIC SHIELD over the hips, and between them the movable BANDS (nine, each a raised ring of plates parted by a fold of
# pinkish skin); the small narrow HEAD with its own bony head shield on the crown, a long tapering pointed snout and a
# small pig-like nose pad, small eyes, two TALL upright oval ears close together at the back of the skull; a long
# tapering TAIL armoured in rings down to a point; short legs, the forefeet with four strong claws (the middle two the
# longest), the hind feet five. Grey-brown armour with yellowish edges, pinkish skin, sparse pale hair underneath.
# Written whole on bigA_lib's quadruped template (the rig from these numbers, the sculpt laid on its joints).
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bigA_lib import *

# the carapace: a DOME over the whole back (an ellipsoid riding high) and a SKIRT down each flank (a flat ellipsoid), so
# the section is an arch with steep sides and its edge hangs 4 cm off the ground; the nine bands raised rings round
# both in the middle, dark skin folds painted between them; the two shields the dome itself in the `scales` coat in
# front of and behind the bands. (No carving: a `sub` carves every bone's shapes, the legs too.)
DOME_C, DOME_R = [-0.02, 0.122, 0.0], [0.195, 0.083, 0.094]
SKIRT_C, SKIRT_R = [-0.02, 0.083, 0.068], [0.175, 0.042, 0.03]
BAND_X = [-0.078 + 0.0128 * i for i in range(9)]   # the nine bands' centres (back to front)
def section(x, C, R):
    t = (x - C[0]) / R[0]; return math.sqrt(max(0.0, 1 - t * t))

def shell():
    S = [ell("dome", DOME_C, DOME_R, "@shell", k=0.01, pat="scales", frame="body"),
         ell("skirt", SKIRT_C, SKIRT_R, "@shell", k=0.022, pat="scales", frame="body", mirror=True)]
    for i, x in enumerate(BAND_X):
        f, g = section(x, DOME_C, DOME_R), section(x, SKIRT_C, SKIRT_R)
        S += [ell(f"band{i}", [x, DOME_C[1], 0], [0.0058, DOME_R[1] * f + 0.008, DOME_R[2] * f + 0.008], "@band", k=0.0015, kc=0.0012),
              ell(f"bandS{i}", [x, SKIRT_C[1], SKIRT_C[2]], [0.0058, SKIRT_R[1] * g + 0.007, SKIRT_R[2] * g + 0.007], "@band", k=0.0015, kc=0.0012, mirror=True)]
    for i in range(10):
        x = BAND_X[0] - 0.0064 + 0.0128 * i
        S += [paint(f"fold{i}", [x, DOME_C[1] - 0.02, 0], [0.0022, DOME_R[1] + 0.03, DOME_R[2] + 0.02], "@fold", kc=0.0015)]
    # the skirt's margin: a paler rim of marginal scutes all round the lower edge
    S += [paint("rim", [-0.02, 0.046, 0], [0.21, 0.009, 0.11], "@edge", kc=0.005)]
    # the underside: bare pinkish skin, sparse pale hair, set in under the shell (the shell's floor painted skin)
    S += [ell("belly", [-0.02, 0.068, 0], [0.15, 0.035, 0.058], "@belly", k=0.015, kc=0.006, hair=0.6),
          ]
    return S

P = {
    "rear": [-0.09, 0.11, 0.11, 0.08, 0.09], "front": [0.08, 0.1, 0.08, 0.07, 0.08],
    "hind": [-0.11, 0.085, 0.055, 0.04], "fore": [0.095, 0.08, 0.05, 0.035],
    "radii": [0.022, 0.016, 0.012], "foot": [0.02, 0.007, 0.014], "hfoot": 1.6, "hfootW": 0.85, "fpaw": 1.0,
    "neck": [0.13, 0.1, 0, 0.185, 0.1, 0, 0.035, 0.03],
    "H": [0.205, 0.1], "N": [0.305, 0.06], "nr": 0.006,
    "skull": [0.04, 0.032, 0.03], "snout": [0.017, 0.0075],
    "eye": [0.222, 0.108, 0.021, 0.0042], "sink": 0.55, "socket": 1.15,
    "ear": {"rig": [0.19, 0.125, 0.018, 0.18, 0.17, 0.03, 0.008, 0.005], "L": 0.042, "W": 0.0145, "up": [-0.22, 1, 0.3],
            "face": [0.6, 0.1, 0.8], "thick": 0.0018, "cup": 0.75, "tipness": 0.75, "off": [0.0, -0.004, -0.003], "rootHalf": 0.7},
    "tl": 0, "headForm": "rodent", "headTurn": 18, "shy": 5,
    "trunk": shell(),
    "tail": {"start": [-0.205, 0.085], "phi": 192, "turn": 8, "len": 0.34, "r": [0.028, 0.0025], "pow": 1.15, "n": 6, "sway": 10, "speed": 0.5,
             "pts": 20, "k": 0.012, "kc": 0.001,
             "bands": [[round(f, 3), round(f + 0.014, 3), "#6a5a50"] for f in [0.04 + j * 0.055 for j in range(15)]]},
    "ftoes": {"n": 4, "L": 0.008, "r": 0.003, "spread": 0.012, "claw": "@claw", "clawL": 0.016, "color": "@foot"},
    "htoes": {"n": 5, "L": 0.008, "r": 0.003, "spread": 0.014, "claw": "@claw", "clawL": 0.011, "color": "@foot"},
    "drop": ("whiskerPad", "cheek", "lip"),
    "set": {"arm": {"color": "@leg", "hair": 0.4}, "thigh": {"color": "@leg", "hair": 0.4}, "neck": {"color": "@face"}, "throat": {"color": "@chin"},
            "skull": {"color": "@face"}, "bridge": {"color": "@face"}, "snout": {"color": "@face"}, "jaw": {"color": "@chin"},
            "noseTip": {"color": "@nose"}},
}
cols = {"shell": "#8e7e72", "band": "#887868", "edge": "#b8a88a", "skin": "#a88c84", "belly": "#b49a8e", "face": "#86766a", "fold": "#5e4c46",
        "head": "#8e7e72", "leg": "#5e504a", "foot": "#564842", "hand": "#564842", "claw": "#3a3028", "nose": "#5a4440",
        "ear": "#7a6a62", "earIn": "#b89a92", "lid": "#3a2e2a", "eye": "#0a0706", "muzzle": "#9a8a80", "chin": "#8a766c",
        "pad": "#9a8a80", "cheek": "#9a8a80", "tail": "#8e7e72", "ring": "#6a5a50", "body": "#8e7e72", "front": "#8e7e72", "tooth": "#e8e0d0"}

def extra(J, R, eyes):
    S = []
    # the HEAD SHIELD: a bony plate over the crown and forehead, its rim proud of the skin
    S += [ell("headShield", [0.21, 0.122, 0], [0.04, 0.012, 0.024], "@shell", k=0.004, kc=0.002, bone="head", rot=[0, 0, -14], pat="scales", frame="body"),
          ell("noseShield", [0.258, 0.092, 0], [0.045, 0.009, 0.0135], "@shell", k=0.006, kc=0.002, bone="head", rot=[0, 0, -22], pat="scales", frame="body")]
    # the snout's tip: a small piggish pad, the nostrils in it
    S += [ell("nostril", [0.318, 0.058, 0.004], [0.002, 0.003, 0.0018], "@nose", k=0.001, bone="head", op="sub", mirror=True),
          ell("mouth", [0.29, 0.046, 0], [0.018, 0.0012, 0.006], "@nose", k=0.001, bone="head", op="sub")]
    # the legs' scaly fronts: a few plates painted on the forearm and shank
    S += [paint("armScale", ["$legFLl", 0.008, -0.01, 0.0], [0.01, 0.02, 0.012], "@shell", kc=0.004, bone="legFLl", mirror=True),
          paint("shinScale", ["$legHLl", 0.006, -0.01, 0.0], [0.012, 0.022, 0.013], "@shell", kc=0.004, bone="legHLl", mirror=True)]
    # sparse pale hairs along the skirt's lower edge and the belly: the coat (below) does them
    return S

coat = {"gap": 0.009, "len": 0.012, "r": 0.0005, "sides": 3, "lean": 0.75, "vary": 0.3, "skirt": -0.6, "drop": 0.2, "face": 0.0, "rise": 0.2,
        "base": "#d8c8b8", "tip": "#e8dccc", "dark": 0.0, "hold": 0.5}
coats = [{"name": "grey-brown"},
         {"name": "pale", "shell": "#a89888", "band": "#a09080", "edge": "#d8c8a8", "tail": "#a89888", "face": "#a89888", "head": "#a89888"},
         {"name": "dark", "shell": "#6a5c52", "band": "#62554c", "edge": "#b0a080", "tail": "#6a5c52", "face": "#7a6a60", "head": "#6a5c52"}]
about = ("a NINE-BANDED ARMADILLO (2026-11-21, code/tools/creaturegen/rework/bigmam/armadillo.py, on bigA_lib's quadruped template -- "
         "no longer a re-coloured pangolin): 75 cm with its tail, 18 cm high; a high rounded carapace coming down low over the "
         "flanks -- the solid scapular shield over the shoulders and the pelvic shield over the hips, between them nine movable "
         "raised bands parted by folds of pinkish skin, yellowish edges; the small narrow head with its bony head shield, a long "
         "tapering pointed snout ending in a small pig-like pad, small eyes, two tall upright oval ears close together at the back; "
         "a long tail armoured in rings tapering to a point; short legs barely showing below the shell, four strong fore claws and "
         "five hind; sparse pale hair on the belly. Coats: grey-brown, pale, dark")
build_quad("armadillo", P, cols, extra, about, coats=coats, shade={"back": 0.92, "belly": 1.1, "on": "@shell"},
           mesh={"tris": [9000, 2600], "focus": {"head": 6, "footFL": 2, "footHL": 2}}, scx={"patScale": 0.22})
if "--shot" in sys.argv: shot("armadillo", views=sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head,front")
