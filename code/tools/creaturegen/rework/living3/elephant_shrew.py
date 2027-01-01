# THE ELEPHANT SHREW (sengi; the rufous sengi Elephantulus rufescens and its North African kin E. rozeti; 2026-12-21,
# rework/living3/elephant_shrew.py, small/slib.py's quadruped template, built on the house mouse's plan and re-proportioned).
# What makes it a sengi and not a mouse or a shrew: the long thin mobile SNOUT -- a little trunk reaching well out past
# the whiskers, drooping at the tip, the nostrils at its end; BIG dark eyes ringed in white with a dark line behind;
# LONG THIN LEGS, the hind ones longer, the body carried high (it runs along its own cleared trails); long narrow hind
# feet; rounded thin ears; a thin, finely haired tail about as long as head and body, scaly-looking. Soft rufous-grey
# above, white below. Coats: rufous, North African (sandy grey), four-toed (darker).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l3lib import *
from slib import ell, cone, paint, add, lerp

def trad(t):   # a thin tail: 2.3 mm at the root, 0.8 mm near the tip
    return 0.0008 + 0.0013 * (1 - t) ** 1.2 + 0.0006 * max(0.0, 1 - t / 0.12)
P = {
    "rear": [-0.024, 0.043, 0.03, 0.021, 0.02], "front": [0.014, 0.042, 0.024, 0.017, 0.016],
    "hind": [-0.032, 0.04, 0.019, 0.009], "fore": [0.02, 0.038, 0.014, 0.006],
    "radii": [0.0072, 0.0032, 0.0018], "foot": [0.0058, 0.0018, 0.0026], "hfoot": 2.6, "hfootW": 0.65, "fpaw": 0.8, "fleg": 1.0,
    "thigh": 1.45,
    "H": [0.043, 0.053], "N": [0.093, 0.041], "nr": 0.0019,
    "skull": [0.0165, 0.0135, 0.0128], "snout": [0.0042, 0.0019], "cheek": [0.0088, 0.0072, 0.0068],
    "snA": [0.008, -0.002], "ckc": [0.004, -0.004, 0.0058],
    "eye": [0.0485, 0.0585, 0.0093, 0.0042], "sink": 0.5, "socket": 1.06,
    "ear": {"rig": [0.036, 0.064, 0.0085, 0.031, 0.08, 0.016, 0.007, 0.0014], "L": 0.0145, "W": 0.0095, "thick": 0.0005,
            "off": [-0.001, -0.0015, -0.0012], "face": [0.88, 0.05, 0.46], "cup": 0.5, "tipness": 1.1, "rootHalf": 0.6},
    "tail": {"phi": 186, "turn": 14, "len": 0.115, "r": [0.0023, 0.0008], "rad": trad, "pts": 26, "end": "point", "lead": 0.002,
             "k": 0.0011, "kc": 0.0004},
    "whisk": {"len": [0.016, 0.03], "rows": 3, "per": 4, "r": 0.00013},
    "tl": 0, "hair": 0.35, "shy": 10, "headTurn": 40,
    "ftoes": {"n": 4, "color": "@hand"}, "htoes": {"n": 4, "color": "@foot"},
    "trunk": [
        ell("rump", [-0.023, 0.045, 0], [0.026, 0.02, 0.019], "@body", k=0.009, pat="agouti"),
        ell("loin", [-0.004, 0.046, 0], [0.021, 0.017, 0.016], "@body", k=0.008, pat="agouti"),
        ell("chest", [0.014, 0.043, 0], [0.017, 0.0145, 0.0135], "@front", k=0.007, pat="agouti"),
        ell("belly", [-0.005, 0.032, 0], [0.026, 0.008, 0.013], "@belly", k=0.005, kc=0.0025),
        ell("haunch", [-0.03, 0.034, 0.014], [0.019, 0.017, 0.009], "@body", k=0.006, rot=[0, 0, 25], mirror=True, pat="agouti"),
    ],
    "set": {"jaw": {"color": "@muzzle"}, "lip": {"color": "@muzzle"}, "neck": {"pat": "agouti"}, "skull": {"pat": "agouti"}, "thigh": {"pat": "agouti"}, "bridge": {"pat": "agouti"}},
}
cols = {"body": "#8e7058", "front": "#927460", "head": "#8a6e58", "cheek": "#9a806a", "belly": "#ece6dc", "muzzle": "#8c7260", "pad": "#9a8270",
        "chin": "#ece6dc", "nose": "#3a2c28", "tooth": "#e8dcc8", "ear": "#8e7868", "earIn": "#b49a8e", "leg": "#957c68", "foot": "#9c846f",
        "hand": "#b09a88", "tail": "#7a6656", "lid": "#2a1e18", "eye": "#060404", "whisker": "#2a221c", "ring": "#f0ebe2", "line": "#3a2a20",
        "tip": "#4a3a34"}
def extra(J, R, eyes):
    e = eyes["at"]; Nc = [P["N"][0], P["N"][1], 0]
    return [
        # the WHITE EYE RING, the dark line running back from it toward the ear
        paint("eyeRing", e, [0.0062, 0.0058, 0.005], "@ring", 0.0007, bone="head", mirror=True),
        paint("eyeLine", add(e, [-0.008, 0.001, -0.0015]), [0.0055, 0.0014, 0.003], "@line", 0.001, rot=[0, 0, 8], bone="head", mirror=True),
        # the snout's last third darker, nearly naked, the tip turned down a little
        cone("snoutTip", add(Nc, [-0.012, 0.0018, 0]), add(Nc, [0.0015, -0.0012, 0]), 0.0021, 0.0016, "@tip", k=0.0012, kc=0.0005, bone="head"),
    ]
coats = [{"name": "rufous"}, {"name": "rufous"},
         {"name": "North African", "body": "#a08a6e", "front": "#a48e72", "head": "#9c866a", "cheek": "#ac967c", "muzzle": "#9e8870", "leg": "#b09a84"},
         {"name": "four-toed", "body": "#6a5848", "front": "#6e5c4c", "head": "#685646", "cheek": "#786656", "muzzle": "#6c5a4a", "leg": "#806c5c",
          "tail": "#5a4a3e"}]
about = ("THE ELEPHANT SHREW (sengi; rufous sengi Elephantulus rufescens, North African sengi E. rozeti; 2026-12-21, "
         "code/tools/creaturegen/rework/living3/elephant_shrew.py, small/slib.py's quadruped template on the house mouse's plan): "
         "12 cm head-body, carried high on LONG THIN LEGS, the hind ones longer, long narrow hind feet; the long thin mobile "
         "SNOUT reaching well out past the whiskers, its tip darker and turned down; BIG dark eyes in a white ring with a dark "
         "line behind; rounded thin ears; a thin finely haired tail as long as the body. Rufous-grey above, white below. "
         "Coats: rufous, North African (sandy grey; Morocco to Libya), four-toed (darker). It runs and bounds along its trails.")
build_quad("elephant-shrew", P, cols, extra, about, coats=coats, scx={"patScale": 0.06},
           mesh={"tris": [4600, 1300], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
check("creatures/mammals/elephant-shrew")
if "--shot" in sys.argv: face("creatures/mammals/elephant-shrew", "elephant-shrew", 0.06, 0.05, 0.08, views="side,q")
