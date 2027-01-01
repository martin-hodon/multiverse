# THE STAR-NOSED MOLE (Condylura cristata; 2026-12-21, rework/living3/star_nosed_mole.py), on small/slib.py's quadruped
# template, the plan of the European mole (small/mole.py, its numbers copied here and reshaped). What makes it this mole:
# the STAR -- 22 pink fleshy rays (11 a side) ringing the nose tip like a sea-anemone, the two lowest the shortest, the
# nostrils at its centre; a 11 cm dark velvety cylinder, blackish-brown, no neck to be seen; broad spade FOREFEET turned
# out beside the chest with heavy claws, scaly and dark; pinhead eyes, no ear flaps; a LONG thick TAIL (7 cm, near the
# body's length) constricted at its root, swollen with stored fat in winter, scaly-ringed and sparsely haired. Coats:
# blackish-brown, winter (the fat tail), brown.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from l3lib import build_quad, check, face
from slib import ell, cone, horn, paint, add, mul, nrm

P = {
    "rear": [-0.03, 0.027, 0.045, 0.025, 0.027], "front": [0.03, 0.027, 0.041, 0.025, 0.028],
    "hind": [-0.042, 0.0235, 0.034, 0.005], "fore": [0.04, 0.023, 0.052, 0.005],
    "radii": [0.0062, 0.005, 0.0036], "foot": [0.0105, 0.0027, 0.0062], "hfoot": 1.1,
    "H": [0.07, 0.027], "N": [0.106, 0.0225], "nr": 0.0024,
    "skull": [0.022, 0.0185, 0.0195], "snout": [0.0052, 0.0034], "cheek": [0.012, 0.0105, 0.0105], "ckc": [0.004, -0.004, 0.008],
    "eye": [0.0795, 0.0295, 0.0092, 0.0009], "sink": 0.75, "socket": 1.0,
    "ear": {"rig": [0.064, 0.036, 0.014, 0.062, 0.04, 0.017, 0.003, 0.002]},
    "tail": {"phi": 176, "turn": 4, "len": 0.07, "r": [0.0038, 0.0024], "start": [-0.07, 0.03], "end": "round", "pts": 20,
             "rad": lambda t: 0.0017 + 0.0036 * math.sin(math.pi * min(1.0, 0.08 + t * 0.95)) ** 0.6 * (1 - 0.25 * t),
             "bands": [[0.0, 1.0, "@tail"]], "x": {"hair": 0.0}},
    "tl": 0.001, "tw": 0.001, "headForm": False, "headTurn": 22, "shy": 5,
    "whisk": {"len": [0.008, 0.012], "rows": 2, "per": 3},
    "ftoes": {"n": 0}, "htoes": {"n": 5, "L": 0.004, "r": 0.0008},
    "trunk": [
        ell("rump", [-0.034, 0.027, 0], [0.041, 0.025, 0.027], "@body", k=0.013, hair=0.4),
        ell("loin", [0.0, 0.028, 0], [0.042, 0.026, 0.028], "@body", k=0.013, hair=0.4),
        ell("chest", [0.034, 0.027, 0], [0.038, 0.024, 0.028], "@body", k=0.013, hair=0.4),
        ell("belly", [0.0, 0.015, 0], [0.06, 0.012, 0.021], "@belly", k=0.009, kc=0.004),
    ],
    "drop": ("arm", "forearm", "paw", "bridge", "lip", "jaw"),
    "set": {"neck": {"r": [0.027, 0.023, 0.026]}, "throat": {"r": [0.026, 0.015, 0.021]},
            "skull": {"c": [0.067, 0.028, 0], "r": [0.025, 0.0195, 0.0205]}},
}
cols = {"body": "#262224", "front": "#262224", "head": "#282426", "cheek": "#282426", "belly": "#34302e", "leg": "#2a2626", "foot": "#4a3e3a",
        "palm": "#5a4a44", "claw": "#d8ccbc", "muzzle": "#3a3032", "pad": "#3a3032", "nose": "#d27c80", "chin": "#3a3032", "tail": "#3a3230",
        "lid": "#141214", "eye": "#060606", "whisker": "#a8a098", "tooth": "#f0ece4", "star": "#e48a8e", "ringT": "#5a4e4a", "starIn": "#c8686e"}

def extra(J, R, eyes):
    S = []
    N = [P["N"][0], P["N"][1], 0.0]
    # the snout's base: the furred snout running out short to the star
    S += [cone("snoutRoot", [0.088, 0.0255, 0], [0.101, 0.0232, 0], 0.0052, 0.0036, "@muzzle", k=0.003, bone="head", hair=0.3)]
    # THE STAR: 11 rays a side in a ring round the nostril disc, facing forward, the two lowest (nearest the mouth) short
    c = add(N, [0.0012, 0.0, 0.0])
    S += [ell("starDisc", c, [0.0018, 0.0036, 0.0036], "@starIn", k=0.0012, kc=0.0005, bone="head")]
    for i in range(11):
        a = math.radians(-84 + i * (168 / 10))   # -84 (bottom) .. +84 (top), the +z half; mirrored
        L = 0.0042 if i > 0 else 0.0026
        if i == 1: L = 0.0037
        u = [0.0, math.sin(a), math.cos(a)]
        a0 = add(c, [0.0, u[1] * 0.0028, u[2] * 0.0028])
        b0 = add(a0, [L * 0.28, u[1] * L, u[2] * L])
        S += [cone(f"ray{i}", a0, b0, 0.00078, 0.0005, "@star", k=0.0003, kc=0.00015, bone="head", mirror=True)]
    S += [ell("nostril", add(c, [0.0015, 0.0006, 0.0011]), [0.0004, 0.0005, 0.0005], "@starIn", k=0.0002, kc=0.0001, bone="head", mirror=True)]
    # the mouth under the star: a small pale chin
    S += [ell("chinM", [0.096, 0.0175, 0], [0.006, 0.0022, 0.0042], "@chin", k=0.0015, kc=0.0007, bone="head")]
    # THE SPADES: short thick arms out of the chest's sides, the broad palm turned outward (dark, scaly), heavy claws
    z0 = 0.022
    S += [cone("armM", [0.042, 0.019, 0.013], [0.051, 0.0105, z0 + 0.0035], 0.0072, 0.0055, "@body", k=0.0045, bone="legFLu", mirror=True, hair=0.5),
          ell("palm", [0.0545, 0.0105, z0 + 0.006], [0.009, 0.0092, 0.0027], "@palm", k=0.0025, kc=0.001, rot=[18, -15, -15], bone="footFL", mirror=True),
          ell("palmBack", [0.0535, 0.0112, z0 + 0.0025], [0.0078, 0.008, 0.0026], "@foot", k=0.0025, kc=0.0008, rot=[18, -15, -15], bone="footFL", mirror=True)]
    for i in range(5):
        t = (i - 2) / 2
        a = [0.0622 + 0.0017 * (1 - abs(t)), 0.0115 + t * 0.005, z0 + 0.007 - t * 0.0009]
        d = nrm([1.0, t * 0.12 - 0.05, 0.18])
        S += [horn(f"mclaw{i}", [add(a, mul(d, -0.0017)) + [0.0015], add(a, mul(d, 0.0026)) + [0.0011], add(a, mul(d, 0.0058)) + [0.0]], "@claw", "footFL")]
    # the tail's scale RINGS (faint pale bands down it) and its sparse hairs
    from slib import tail_pts
    T = R["tail"]; tp = tail_pts(T, 12, lambda t: 0)
    for i, p in enumerate(tp[1:-1]):
        S += [paint(f"tring{i}", [p[0], p[1], 0], [0.0006, 0.007, 0.007], "@ringT", 0.0004)]
    return S

coats = [{"name": "blackish-brown"}, {"name": "blackish-brown"},
         {"name": "brown", "body": "#3e3028", "front": "#3e3028", "head": "#40322a", "cheek": "#40322a", "belly": "#4a3a30", "leg": "#40322a"}]
about = ("THE STAR-NOSED MOLE (Condylura cristata; 2026-12-21, code/tools/creaturegen/rework/living3/star_nosed_mole.py, small/slib.py's "
         "quadruped template on the European mole's plan): an 11 cm dark velvety cylinder, blackish-brown, no visible neck; the STAR "
         "-- 22 pink fleshy rays (11 a side) ringing the nostrils at the snout's tip, the two lowest the shortest; broad spade "
         "forefeet turned out beside the chest with heavy pale claws; pinhead eyes, no ear flaps; a long thick tail (7 cm) "
         "constricted at the root and swollen along its middle (stored fat), sparsely haired. A wetland mole of eastern North "
         "America that swims and forages under water. Coats: blackish-brown, brown")
build_quad("star-nosed-mole", P, cols, extra, about, coats=coats, shade={"back": 0.95, "belly": 1.05, "on": "@body"},
           mesh={"tris": [5200, 1300], "focus": {"head": 8, "footFL": 3}})
check("creatures/mammals/star-nosed-mole")
if "--shot" in sys.argv: face("creatures/mammals/star-nosed-mole", "star-nosed-mole", 0.1, 0.024, 0.06, views="side,q", look=(1.6, 0.4, 1.0))
