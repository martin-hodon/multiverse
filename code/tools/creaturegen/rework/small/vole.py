# THE FIELD VOLE (2026-11-21, rework/small/vole.py): what makes it a vole and not a mouse -- a stout, rounded body
# low on very short legs (the legs all but lost in the fur), a BLUNT, rounded face with a short muzzle, small eyes,
# small round ears barely showing above the fur, and a SHORT tail (a third of the body, furred, dark above, pale
# below). 10 cm head-body, 3.5 cm tail. Grey-brown, agouti-ticked; a greyish belly. Coats: field vole, the redder
# bank vole (a chestnut back, a longer tail), the water vole (bigger, darker, 20 cm).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.021, 0.026, 0.031, 0.022, 0.022], "front": [0.013, 0.024, 0.025, 0.019, 0.019],
    "hind": [-0.03, 0.023, 0.014, 0.006], "fore": [0.018, 0.022, 0.011, 0.005],
    "radii": [0.007, 0.0042, 0.0028], "foot": [0.0055, 0.0024, 0.0038], "hfoot": 1.9, "fpaw": 0.9,
    "H": [0.036, 0.031], "N": [0.0575, 0.0255], "nr": 0.0026,
    "skull": [0.0165, 0.0135, 0.0135], "snout": [0.0105, 0.0052], "cheek": [0.011, 0.0095, 0.0075],
    "eye": [0.0465, 0.0335, 0.0092, 0.0021], "sink": 0.5,
    "ear": {"rig": [0.031, 0.0415, 0.0095, 0.029, 0.047, 0.0135, 0.0045, 0.002], "L": 0.0065, "W": 0.0055, "thick": 0.0007,
            "off": [-0.001, -0.0025, -0.002], "face": [0.8, 0.1, 0.6], "cup": 0.5},
    "tail": {"phi": 196, "turn": 18, "len": 0.036, "r": [0.0034, 0.0016], "pow": 0.8, "bands": [[0.88, 1.0, "@tailT"]]},
    "whisk": {"len": [0.012, 0.02], "rows": 3, "per": 4},
    "tl": 0.0022, "tw": 0.0024,
    "hair": 0.4, "kb": 0.55,
    "trunk": [
        ell("rump", [-0.022, 0.027, 0], [0.033, 0.024, 0.024], "@body", k=0.011, pat="agouti"),
        ell("loin", [-0.003, 0.029, 0], [0.03, 0.023, 0.023], "@body", k=0.011, pat="agouti"),
        ell("chest", [0.016, 0.025, 0], [0.024, 0.019, 0.019], "@front", k=0.01, pat="agouti"),
        ell("belly", [-0.004, 0.015, 0], [0.034, 0.01, 0.017], "@belly", k=0.007, kc=0.003),
    ],
    "set": {"neck": {"pat": "agouti"}, "skull": {"pat": "agouti"}, "thigh": {"pat": "agouti"}},
}
cols = {"body": "#6b5846", "front": "#6e5b48", "head": "#6a5846", "cheek": "#75624e", "belly": "#a9a297", "muzzle": "#6f5d4b", "pad": "#7d6c5c",
        "chin": "#a39c90", "nose": "#6a4a46", "tooth": "#e0b060", "ear": "#6a5646", "earIn": "#9c8478", "leg": "#6a5a4c", "foot": "#9a8a7c",
        "hand": "#9a8a7c", "tail": "#5e4c3e", "tailT": "#3e3228", "lid": "#1e1612", "eye": "#140c08", "whisker": "#c8c0b4"}
def extra(J, R, eyes):
    # the tail pale beneath (a paint down its underside), the muzzle's underside pale
    T = R["tail"]; pts = tail_pts(T, 4, lambda t: 0)
    return [paint("tailUnder", add(pts[2][:3], [0, -0.003, 0]), [0.022, 0.0022, 0.004], "@belly", 0.0012, bone="tail", rot=[0, 0, -12])]
coats = [{"name": "field vole"}, {"name": "field vole"},
         {"name": "bank vole", "body": "#8a4e2e", "front": "#8a5232", "head": "#86502e", "cheek": "#8e5a3a", "muzzle": "#80583a", "belly": "#b8aa98", "chin": "#bcae9c", "tail": "#6a4a34"},
         {"name": "water vole", "scale": 1.9, "body": "#4e3e32", "front": "#503f33", "head": "#4c3c30", "cheek": "#56463a", "muzzle": "#54443a", "belly": "#7a6e62", "chin": "#7c7064", "tail": "#3e322a", "foot": "#6e5e52", "hand": "#6e5e52"}]
about = ("a FIELD VOLE (2026-11-21, code/tools/creaturegen/rework/small/vole.py, slib.py's quadruped template): 10 cm head-body, a stout "
         "rounded body low on short legs, a blunt rounded face with a short muzzle and small eyes, small round ears barely above "
         "the fur, a short furred tail (3.5 cm) dark above, pale beneath; grey-brown agouti over a greyish belly. Coats: field "
         "vole, the chestnut bank vole, the water vole (1.9x, darker)")
build_quad("vole", P, cols, extra, about, coats=coats, scx={"patScale": 0.07})
if "--shot" in sys.argv: shot("vole")
