# THE ALPINE MARMOT (2026-11-21, rework/small/marmot.py): a ground squirrel built heavy -- 50 cm and 5 kg, a thick
# barrel of a body low on short, strong legs with dark clawed feet; a broad, blunt, flat-topped head with small round
# ears set low and wide, small eyes, a short deep muzzle; the face PALE round the nose and mouth under a DARK crown; a
# bushy 15 cm tail, dark toward its tip. Grizzled grey-brown, the belly and legs rusty. Coats: Alpine, yellow-bellied,
# the woodchuck (groundhog: reddish-brown, dark feet), the hoary marmot (silver-grey, black feet, a black-and-white face).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.1, 0.13, 0.15, 0.11, 0.115], "front": [0.085, 0.124, 0.12, 0.095, 0.1],
    "hind": [-0.13, 0.1, 0.075, 0.035], "fore": [0.11, 0.096, 0.065, 0.033],
    "radii": [0.04, 0.022, 0.016], "foot": [0.03, 0.011, 0.019], "hfoot": 1.8, "fpaw": 0.95,
    "H": [0.225, 0.165], "N": [0.298, 0.145], "nr": 0.012,
    "skull": [0.062, 0.05, 0.054], "snout": [0.036, 0.017], "cheek": [0.04, 0.034, 0.033], "ckc": [0.02, -0.018, 0.026],
    "skc": [-0.004, 0.0],
    "eye": [0.265, 0.18, 0.039, 0.0095], "sink": 0.55,
    "ear": {"rig": [0.2, 0.208, 0.045, 0.195, 0.226, 0.06, 0.014, 0.01], "L": 0.02, "W": 0.019, "thick": 0.0022,
            "off": [-0.003, -0.006, -0.004], "face": [0.8, 0.15, 0.58], "cup": 0.5},
    "tail": {"phi": 196, "turn": 30, "len": 0.16, "r": [0.022, 0.024], "pts": 14, "end": ""},
    "whisk": {"len": [0.05, 0.08], "rows": 4, "per": 3, "r": 0.0007},
    "tl": 0.01, "tw": 0.011,
    "hair": 0.6, "fleg": 1.2, "thigh": 1.1,
    "ftoes": {"n": 4, "claw": "@claw", "clawL": 0.012}, "htoes": {"n": 5, "claw": "@claw", "clawL": 0.012},
    "trunk": [
        ell("rump", [-0.1, 0.132, 0], [0.155, 0.112, 0.118], "@body", k=0.045, pat="agouti"),
        ell("loin", [-0.005, 0.14, 0], [0.12, 0.103, 0.11], "@body", k=0.045, pat="agouti"),
        ell("chest", [0.09, 0.124, 0], [0.11, 0.094, 0.1], "@front", k=0.04, pat="agouti"),
        ell("belly", [-0.01, 0.075, 0], [0.15, 0.04, 0.08], "@belly", k=0.03, kc=0.012),
    ],
    "drop": ("tail",),
    "set": {"neck": {"pat": "agouti", "r": [0.07, 0.062, 0.068]}, "skull": {"pat": "agouti"}, "thigh": {"pat": "agouti"}, "arm": {"pat": "agouti"}},
}
cols = {"body": "#7c6852", "front": "#7e6a54", "head": "#5a4a3c", "cheek": "#8a7660", "belly": "#a8784a", "muzzle": "#a89a86", "pad": "#b8ac98",
        "chin": "#c8bca8", "nose": "#2a2220", "tooth": "#d88a3a", "ear": "#6a5846", "earIn": "#8a7460", "leg": "#6e5844", "foot": "#3a2e26",
        "hand": "#3a2e26", "claw": "#1e1a18", "tail": "#6a5642", "tailT": "#2a221c", "lid": "#1e1612", "eye": "#0a0606", "whisker": "#1e1a18",
        "crown": "#3e3228", "bridgeC": "#b4a894", "tailTip": "#8a7864"}
def extra(J, R, eyes):
    T = R["tail"]
    rad = lambda t: 0.019 + 0.008 * min(1.0, t / 0.4) - 0.01 * max(0.0, (t - 0.85) / 0.15) ** 2
    core = lambda t: rad(t) * 0.6
    tail = bushy_tail(T, core, "@tail", n=8, hair=1, coat=1.0)
    tp = tail_pts(T, 10, lambda t: 0)
    return tail + [
        paint("tailTip", tp[9][:3], [0.03, 0.035, 0.035], "@tailT", 0.008, bone=tail_bones(T)[-1]),
        # the DARK CROWN from between the eyes back over the skull, the PALE muzzle and the pale bar between the eyes
        paint("crown", [0.222, 0.2, 0], [0.06, 0.03, 0.05], "@crown", 0.012, bone="head"),
        paint("bridgeP", [0.275, 0.17, 0], [0.03, 0.014, 0.03], "@bridgeC", 0.007, bone="head"),
    ]
coats = [{"name": "Alpine"}, {"name": "Alpine"},
         {"name": "yellow-bellied", "body": "#8a7458", "front": "#8c765a", "belly": "#d8a850", "leg": "#c89850", "head": "#4a3c30", "crown": "#2e2620", "tail": "#7a6448"},
         {"name": "woodchuck", "body": "#7a5a3e", "front": "#7c5c40", "head": "#5e4632", "crown": "#4a3828", "belly": "#9a6a42", "leg": "#3a2a20",
          "muzzle": "#a08a74", "bridgeC": "#7a5a3e", "tail": "#5a4230", "tailT": "#3a2a20", "cheek": "#86684c"},
         {"name": "hoary", "body": "#b8b4aa", "front": "#bcb8ae", "head": "#2a2624", "crown": "#1e1a18", "belly": "#c8c0b0", "leg": "#3a3430", "foot": "#1e1a18",
          "hand": "#1e1a18", "muzzle": "#ece8e0", "bridgeC": "#ece8e0", "cheek": "#d8d4cc", "tail": "#8a7458", "tailT": "#4a3c30"}]
about = ("an ALPINE MARMOT (2026-11-21, code/tools/creaturegen/rework/small/marmot.py, slib.py's quadruped template): 50 cm, a thick heavy "
         "ground squirrel low on short strong legs with dark clawed feet; a broad blunt flat-topped head, small round ears set low "
         "and wide, small eyes, a short deep muzzle -- pale round the nose and mouth under a dark crown; a bushy 15 cm tail dark at "
         "its tip; grizzled grey-brown, the belly rusty. Coats: Alpine, yellow-bellied, woodchuck, hoary")
# the TAIL'S FUR: a coat of long hairs on the slim tail core only (bodymesh.js quills), lying back along it
coat = {"gap": 0.0034, "len": 0.026, "r": 0.0011, "sides": 3, "lean": 0.8, "vary": 0.25, "skirt": -1.1, "drop": 0, "face": 0.95, "rise": 0,
        "base": "@tail", "tip": "@tailTip", "dark": 0, "hold": 0.5}
build_quad("marmot", P, cols, extra, about, coats=coats, extra={"shy": 6}, scx={"coat": coat}, mesh={"tris": [5600, 1600], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
if "--shot" in sys.argv: shot("marmot")
