# THE GREATER BILBY (Macrotis lagotis; 2026-12-21, rework/living3/bilby.py, small/slib.py's quadruped template on the
# rabbit's plan (living3/rabbit.py) and re-made). What makes it a bilby and not a rabbit or a hare: a BANDICOOT -- the
# head long and tapering to a slender POINTED SNOUT with a pink nose; very long, thin, nearly naked PINK EARS (rabbit-
# like, but narrower at the root and rounded at the tip); a crouched body with the rump high, long hind feet (it stands
# on them like a kangaroo's), strong clawed forefeet for digging; a long TAIL carried out stiffly, grey at the root, then
# BLACK, then WHITE to the tip, with a crest of long hair along its top. Soft silky blue-grey fur, a white belly and pale
# cheeks. Coats: blue-grey, fawn-grey.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l3lib import *
from slib import ell, cone, paint, sph, add, lerp, tail_pts

def trad(t):   # the tail: thick at the root, slim along the middle, the crest making the black-and-white part fuller
    return 0.0055 + 0.009 * (1 - t) ** 2.2 + 0.002 * max(0.0, 1 - abs(t - 0.62) / 0.3)
P = {
    "rear": [-0.075, 0.15, 0.095, 0.08, 0.07], "front": [0.06, 0.122, 0.07, 0.06, 0.052],
    "hind": [-0.09, 0.108, 0.045, 0.056], "fore": [0.08, 0.096, 0.03, 0.044],
    "radii": [0.022, 0.0105, 0.0072], "foot": [0.017, 0.0095, 0.011], "hfoot": 2.5, "hfootW": 0.6, "fpaw": 1.0, "fleg": 0.9,
    "H": [0.155, 0.175], "N": [0.276, 0.136], "nr": 0.0052,
    "skull": [0.044, 0.036, 0.034], "snout": [0.023, 0.0072], "cheek": [0.03, 0.024, 0.021],
    "skc": [-0.006, 0.004], "ckc": [0.014, -0.01, 0.014], "snA": [0.02, -0.004],
    "eye": [0.176, 0.185, 0.0245, 0.0072], "sink": 0.5, "socket": 1.08,
    "ear": {"rig": [0.142, 0.206, 0.016, 0.124, 0.29, 0.032, 0.022, 0.005], "L": 0.104, "W": 0.034, "thick": 0.0015,
            "off": [-0.002, -0.006, -0.004], "face": [0.8, 0.05, 0.6], "cup": 0.6, "tipness": 0.9, "rootHalf": 0.62},
    "tail": {"phi": 172, "turn": 6, "len": 0.22, "r": [0.014, 0.006], "rad": trad, "pts": 26, "end": "point", "lead": 0.012,
             "k": 0.005, "kc": 0.0015, "sway": 10,
             "bands": [[0.0, 0.3, "@tail"], [0.36, 0.62, "@black"], [0.68, 1.0, "@white"]], "x": {"bandEdge": 0.02}},
    "whisk": {"len": [0.035, 0.06], "rows": 3, "per": 4, "r": 0.00025},
    "tl": 0, "hair": 0.6, "kb": 0.6,
    "headForm": "rodent", "shy": 9, "headTurn": 30,
    "ftoes": {"n": 3, "color": "@hand", "claw": "@claw", "clawL": 0.011}, "htoes": {"n": 3, "color": "@foot", "claw": "@claw", "clawL": 0.007},
    "trunk": [
        ell("rump", [-0.07, 0.15, 0], [0.088, 0.072, 0.062], "@body", k=0.03, hair=0.6, pat="agouti"),
        ell("loin", [-0.005, 0.146, 0], [0.08, 0.064, 0.06], "@body", k=0.028, hair=0.6, pat="agouti"),
        ell("chest", [0.065, 0.125, 0], [0.06, 0.054, 0.048], "@front", k=0.026, hair=0.6, pat="agouti"),
        ell("belly", [-0.015, 0.088, 0], [0.085, 0.028, 0.04], "@belly", k=0.018, kc=0.009),
        ell("haunch", [-0.07, 0.088, 0.044], [0.074, 0.062, 0.034], "@body", k=0.028, rot=[0, 0, 26], mirror=True, pat="agouti"),
    ],
    "set": {"neck": {"pat": "agouti"}, "skull": {"pat": "agouti"}, "thigh": {"pat": "agouti"}, "bridge": {"pat": "agouti"}},
}
cols = {"body": "#8c8c94", "front": "#909098", "head": "#8a8a90", "cheek": "#b4b0ac", "belly": "#eeebe6", "muzzle": "#a8a2a0", "pad": "#c8b8b4",
        "chin": "#cfcac6", "nose": "#d89a9a", "tooth": "#f0e8d8", "ear": "#c8a4a0", "earIn": "#e2b4b0", "leg": "#8e8e96", "foot": "#8e8e96",
        "hand": "#c8beb8", "claw": "#e8e0d4", "tail": "#8a8a90", "black": "#141212", "white": "#f4f2ee", "lid": "#2a2224", "eye": "#0a0606",
        "whisker": "#2a2626", "sole": "#a8a0a0", "earRim": "#9a9096"}
def extra(J, R, eyes):
    e = eyes["at"]
    return [
        # the ears' outer root furred grey (the rest of the ear naked pink)
        paint("earBase", add(J["earL"], [-0.004, 0.006, 0.002]), [0.012, 0.018, 0.01], "@earRim", 0.004, bone="earL", mirror=True),
        paint("soleH", add(J["footHL"], [0.03, -0.007, 0]), [0.05, 0.005, 0.009], "@sole", 0.002, bone="footHL", mirror=True),
        # (2026-12-21 polish: from low three-quarter views the long hind foot -- a thin flat ellipsoid -- showed as a grey
        #  PLATE: now an instep and a heel round it out, fur-blended into it, so it reads as a long narrow furred foot)
        ell("instep", add(J["footHL"], [0.012, 0.0055, 0]), [0.034, 0.0125, 0.0092], "@foot", k=0.007, bone="footHL", mirror=True, hair=0.6),
        ell("hheel", add(J["footHL"], [-0.004, 0.009, 0]), [0.014, 0.013, 0.0095], "@foot", k=0.006, bone="footHL", mirror=True, hair=0.6),
        paint("eyeDark", add(e, [0.004, -0.002, 0]), [0.011, 0.0065, 0.006], "@cheek", 0.002, bone="head", mirror=True),
    ]
coats = [{"name": "blue-grey"}, {"name": "blue-grey"},
         {"name": "fawn-grey", "body": "#9a9086", "front": "#9e948a", "head": "#988e84", "leg": "#9a9086", "foot": "#9a9086", "tail": "#988e84"}]
about = ("THE GREATER BILBY, Macrotis lagotis (2026-12-21, code/tools/creaturegen/rework/living3/bilby.py, small/slib.py's quadruped "
         "template on the rabbit's plan): a desert BANDICOOT, 40 cm head-body, crouched with the rump high on long hind feet; a "
         "long head tapering to a slender POINTED SNOUT with a pink nose; very long, thin, nearly naked PINK EARS (9 cm); strong "
         "clawed forefeet for digging; a 22 cm TAIL held out stiffly -- grey at the root, then BLACK, then WHITE to the tip, "
         "crested above. Soft silky blue-grey fur, white below. Coats: blue-grey, fawn-grey. Australia only.")
build_quad("bilby", P, cols, extra, about, coats=coats, scx={"patScale": 0.12},
           mesh={"tris": [5600, 1500], "focus": {"head": 6, "footFL": 2, "footHL": 2, "earL": 3}})
check("creatures/mammals/bilby")
if "--shot" in sys.argv: face("creatures/mammals/bilby", "bilby", 0.19, 0.18, 0.3, views="side,q")
