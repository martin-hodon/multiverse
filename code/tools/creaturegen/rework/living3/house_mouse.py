# THE HOUSE MOUSE (Mus musculus; 2026-12-20, rework/living3/house_mouse.py, small/slib.py's quadruped template).
# What makes it a mouse and not a rat, vole or gerbil: TINY (8 cm head-body, ~20 g), slim and light on thin legs; a
# POINTED, fairly long snout with a pink nose far out in front of long whiskers; BIG, ROUND, thin, nearly naked ears
# (half the head's length, standing out from the sides of the crown); prominent bulging black eyes; a LONG THIN NAKED
# TAIL as long as head and body, scaly and ringed, pinkish-grey, hardly thicker at the root than the rest; small pink
# hands and long narrow pink hind feet. Wild coat agouti grey-brown above, a buff-grey belly hardly paler (not a wood
# mouse's white). Coats: wild, the white lab/fancy mouse (pink ears, red eyes), black, a fawn fancy.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l3lib import *
from slib import ell, paint, tail_pts, add

def trad(t):   # the naked tail: 1.7 mm at the root narrowing to 0.6 mm, thinning fast over the first tenth
    return 0.0007 + 0.0009 * (1 - t) ** 1.1 + 0.0005 * max(0.0, 1 - t / 0.12)
P = {
    "rear": [-0.015, 0.022, 0.021, 0.0148, 0.0142], "front": [0.009, 0.0198, 0.0165, 0.0122, 0.0118],
    "hind": [-0.021, 0.0192, 0.0105, 0.0046], "fore": [0.0125, 0.0182, 0.0078, 0.0034],
    "radii": [0.0052, 0.0024, 0.0014], "foot": [0.004, 0.0014, 0.0019], "hfoot": 2.3, "hfootW": 0.75, "fpaw": 0.8, "fleg": 1.0,
    "H": [0.0275, 0.0275], "N": [0.0505, 0.0218], "nr": 0.0015,
    "skull": [0.0126, 0.0097, 0.0093], "snout": [0.0066, 0.0024], "cheek": [0.0072, 0.0058, 0.0056],
    "snA": [0.0035, -0.0012],
    "eye": [0.0358, 0.03, 0.0062, 0.0026], "sink": 0.38, "socket": 1.05,
    "ear": {"rig": [0.0235, 0.0358, 0.0068, 0.0205, 0.0473, 0.0125, 0.006, 0.0012], "L": 0.0122, "W": 0.0074, "thick": 0.00035,
            "off": [-0.0008, -0.0012, -0.001], "face": [0.9, 0.05, 0.42], "cup": 0.45, "tipness": 1.12, "rootHalf": 0.55},
    "tail": {"phi": 184, "turn": 16, "len": 0.082, "r": [0.0017, 0.0007], "rad": trad, "pts": 26, "end": "point", "lead": 0.002,
             "k": 0.0009, "kc": 0.0003},
    "whisk": {"len": [0.016, 0.028], "rows": 4, "per": 4, "r": 0.00012},
    "tl": 0.0018, "tw": 0.0016,
    "hair": 0.3,
    "ftoes": {"n": 4, "color": "@hand"}, "htoes": {"n": 5, "color": "@foot"},
    "trunk": [
        ell("rump", [-0.0145, 0.0238, 0], [0.0205, 0.0162, 0.0148], "@body", k=0.0075, pat="agouti"),
        ell("loin", [-0.001, 0.0242, 0], [0.017, 0.0138, 0.0128], "@body", k=0.007, pat="agouti"),
        ell("chest", [0.0105, 0.0207, 0], [0.0145, 0.0112, 0.0106], "@front", k=0.006, pat="agouti"),
        ell("belly", [-0.003, 0.0133, 0], [0.022, 0.0068, 0.0108], "@belly", k=0.0045, kc=0.002),
    ],
    "set": {"neck": {"pat": "agouti"}, "skull": {"pat": "agouti"}, "thigh": {"pat": "agouti", "r": [0.0062, 0.0085, 0.0058]},
            "bridge": {"pat": "agouti"}},
}
cols = {"body": "#76675a", "front": "#7a6b5d", "head": "#776859", "cheek": "#86776a", "belly": "#b4aa9a", "muzzle": "#7e6f62", "pad": "#9a8c80",
        "chin": "#b8ae9e", "nose": "#d8a0a0", "tooth": "#e2bc70", "ear": "#a88a84", "earIn": "#d0aaa4", "leg": "#8a7a6c", "foot": "#e2bcb4",
        "hand": "#e2bcb4", "tail": "#b8a49e", "lid": "#3a2a24", "eye": "#060404", "whisker": "#3a322c"}
def extra(J, R, eyes):
    # the tail's scale RINGS: thin darker bands all down it (paints across it, laid on the sweep at its points)
    T = R["tail"]; pts = tail_pts(T, 24, trad)
    out = []
    for i in range(2, 24, 2):
        p = pts[i]; rr = trad(i / 24) * 1.25
        out.append(paint(f"ring{i}", p[:3], [0.0006, rr * 1.4, rr * 1.4], "@ring", 0.0002, bone="tail"))
    # the ear's thin edge darker; the nose's tip and the lower lip pink
    return out
cols["ring"] = "#a08c86"
coats = [{"name": "wild"}, {"name": "wild"}, {"name": "wild"},
         {"name": "white", "body": "#f2eeea", "front": "#f2eeea", "head": "#f2eeea", "cheek": "#f4f0ec", "muzzle": "#f2eeea", "pad": "#f0e8e4",
          "belly": "#f6f2ee", "chin": "#f6f2ee", "leg": "#f0ece8", "ear": "#ecc4c0", "earIn": "#f0b8b4", "eye": "#b01818", "lid": "#d8a0a0",
          "whisker": "#f4f0ec", "tail": "#e8c8c4", "ring": "#dcbab6"},
         {"name": "black", "body": "#2a2624", "front": "#2c2826", "head": "#2a2624", "cheek": "#322e2c", "muzzle": "#322e2c", "pad": "#3a3634",
          "belly": "#3a3634", "chin": "#3e3a38", "leg": "#34302e", "ear": "#4a3e3c", "earIn": "#6a5654", "tail": "#4a4240", "ring": "#3c3432"},
         {"name": "fawn", "body": "#c4945e", "front": "#c89862", "head": "#c29260", "cheek": "#d0a472", "muzzle": "#cc9e6a", "pad": "#dcb88e",
          "belly": "#e8d8c0", "chin": "#ecdcc4", "leg": "#c89a66", "eye": "#701818"}]
about = ("THE HOUSE MOUSE, Mus musculus (2026-12-20, code/tools/creaturegen/rework/living3/house_mouse.py, small/slib.py's quadruped "
         "template, written whole): 8 cm head-body, slim on thin legs; a pointed snout with a pink nose out in front of long "
         "whiskers; BIG round thin ears standing out from the crown; bulging black eyes; a long thin NAKED tail as long as the "
         "body (8 cm), pinkish grey and ringed with scales; small pink hands and long narrow pink hind feet. Agouti grey-brown "
         "above, a buff-grey belly. Coats: wild, white (red eyes), black, fawn. Lives with people everywhere.")
build_quad("house-mouse", P, cols, extra, about, coats=coats, scx={"patScale": 0.05},
           mesh={"tris": [4200, 1200], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
check("creatures/mammals/house-mouse")
if "--shot" in sys.argv: shot("creatures/mammals/house-mouse", "house-mouse", sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
