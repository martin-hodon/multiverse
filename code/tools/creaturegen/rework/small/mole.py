# THE EUROPEAN MOLE (2026-11-21, rework/small/mole.py): a digger built as a velvet CYLINDER -- 14 cm, no neck you can
# see (the head runs straight on out of the shoulders), the body a sausage low to the ground; the FOREPAWS are broad
# pink SHOVELS, wider than long, turned palm-outward to the sides beside the chest, five heavy flat claws along their
# edge; a naked PINK pointed snout, mobile, far past the mouth; the eyes tiny, pinheads buried in the fur; NO ear flaps;
# small pink hind feet; a short club tail held up. Velvet black-grey fur that lies either way. Coats: black, grey,
# cream (a known rarity), apricot.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.035, 0.03, 0.055, 0.028, 0.03], "front": [0.035, 0.03, 0.05, 0.028, 0.032],
    "hind": [-0.05, 0.024, 0.04, 0.005], "fore": [0.048, 0.026, 0.06, 0.005],
    "radii": [0.007, 0.0055, 0.004], "foot": [0.012, 0.003, 0.007], "hfoot": 1.0,
    "H": [0.082, 0.03], "N": [0.126, 0.025], "nr": 0.0028,
    "skull": [0.026, 0.021, 0.022], "snout": [0.0062, 0.0026], "cheek": [0.014, 0.012, 0.012], "ckc": [0.004, -0.004, 0.009],
    "eye": [0.093, 0.033, 0.0105, 0.0011], "sink": 0.75, "socket": 1.0,
    "ear": {"rig": [0.075, 0.04, 0.016, 0.072, 0.045, 0.02, 0.003, 0.002]},
    "tail": {"phi": 160, "turn": -10, "len": 0.03, "r": [0.0042, 0.0034], "start": [-0.083, 0.034], "end": "round"},
    "tl": 0.0012, "tw": 0.0012, "headForm": False, "headTurn": 20, "shy": 5,
    "whisk": {"len": [0.012, 0.018], "rows": 3, "per": 3},
    "ftoes": {"n": 0}, "htoes": {"n": 5, "L": 0.0045, "r": 0.0009},
    "trunk": [
        ell("rump", [-0.04, 0.03, 0], [0.05, 0.028, 0.03], "@body", k=0.015),
        ell("loin", [0.0, 0.031, 0], [0.05, 0.029, 0.031], "@body", k=0.015),
        ell("chest", [0.04, 0.03, 0], [0.045, 0.027, 0.032], "@body", k=0.015),
        ell("belly", [-0.0, 0.017, 0], [0.07, 0.014, 0.024], "@belly", k=0.01, kc=0.004),
    ],
    "drop": ("arm", "forearm", "paw", "bridge"),
    "set": {"neck": {"r": [0.032, 0.026, 0.03]}, "throat": {"r": [0.03, 0.017, 0.024]},
            "skull": {"c": [0.078, 0.031, 0], "r": [0.03, 0.022, 0.024]}},
}
cols = {"body": "#2a2a2e", "front": "#2a2a2e", "head": "#2c2c30", "cheek": "#2c2c30", "belly": "#36363a", "leg": "#2c2c30", "foot": "#e2a6a2",
        "palm": "#e8b0aa", "claw": "#f0e4d6", "muzzle": "#d8968e", "pad": "#d8968e", "nose": "#d48a84", "chin": "#d8968e", "tail": "#2c2c30",
        "lid": "#1a1a1c", "eye": "#060606", "whisker": "#d8d0c8", "tooth": "#f0ece4"}
def extra(J, R, eyes):
    S = []
    # the snout's base, where the fur stops and the pink starts
    S += [cone("snoutRoot", [0.1, 0.028, 0], [0.114, 0.0255, 0], 0.0052, 0.0034, "@muzzle", k=0.003, bone="head")]
    # THE SHOVELS: short thick arms out of the chest's side, the broad pink palm turned OUTWARD (its face to the
    # side, thumb-edge down), a fringe of five heavy flat claws along its front edge
    Q = J["footFL"]
    for side in (1,):
        z0 = 0.026
        S += [cone("armM", [0.05, 0.022, 0.016], [0.06, 0.012, z0 + 0.004], 0.0085, 0.0065, "@body", k=0.005, bone="legFLu", mirror=True, hair=0.6),
              ell("palm", [0.064, 0.012, z0 + 0.007], [0.0105, 0.011, 0.0032], "@palm", k=0.003, kc=0.0012, rot=[18, -15, -15], bone="footFL", mirror=True),
              ell("palmBack", [0.063, 0.013, z0 + 0.003], [0.009, 0.0095, 0.003], "@body", k=0.003, kc=0.001, rot=[18, -15, -15], bone="footFL", mirror=True, hair=0.5)]
        for i in range(5):
            t = (i - 2) / 2
            a = [0.073 + 0.002 * (1 - abs(t)), 0.0135 + t * 0.006, z0 + 0.008 - t * 0.001]
            d = nrm([1.0, t * 0.12 - 0.05, 0.18])
            S += [horn(f"mclaw{i}", [add(a, mul(d, -0.002)) + [0.0018], add(a, mul(d, 0.003)) + [0.0013], add(a, mul(d, 0.0068)) + [0.0]], "@claw", "footFL")]
    return S
coats = [{"name": "black"}, {"name": "black"},
         {"name": "grey", "body": "#5a5a5e", "front": "#5a5a5e", "head": "#5c5c60", "cheek": "#5c5c60", "belly": "#626266", "leg": "#5c5c60", "tail": "#5c5c60"},
         {"name": "cream", "body": "#d8ccb4", "front": "#d8ccb4", "head": "#dacfb8", "cheek": "#dacfb8", "belly": "#e0d6c0", "leg": "#dacfb8", "tail": "#dacfb8"},
         {"name": "apricot", "body": "#b8865a", "front": "#b8865a", "head": "#ba885c", "cheek": "#ba885c", "belly": "#c49870", "leg": "#ba885c", "tail": "#ba885c"}]
about = ("a EUROPEAN MOLE (2026-11-21, code/tools/creaturegen/rework/small/mole.py, slib.py's quadruped template): a 14 cm velvet "
         "cylinder with no visible neck, the head running straight out of the shoulders; broad pink shovel forepaws turned "
         "palm-outward beside the chest with five heavy flat claws; a naked pink pointed snout; pinhead eyes hidden in the fur; "
         "no ear flaps; small pink hind feet; a short club tail held up. Coats: black, grey, cream, apricot")
build_quad("mole", P, cols, extra, about, coats=coats, shade={"back": 0.95, "belly": 1.05, "on": "@body"},
           mesh={"tris": [4800, 1300], "focus": {"head": 6, "footFL": 3}})
if "--shot" in sys.argv: shot("mole")
