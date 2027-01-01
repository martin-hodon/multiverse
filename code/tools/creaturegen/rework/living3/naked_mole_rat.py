# THE NAKED MOLE-RAT (Heterocephalus glaber; 2026-12-21, rework/living3/naked_mole_rat.py), on small/slib.py's quadruped
# template. What makes it one: a 9 cm pink-grey SAUSAGE, near hairless, the loose skin hanging in WRINKLES and folds
# round the body; short splayed legs, big pink feet fringed with stiff hairs; a broad flat head with pinhead eyes and no
# ear flaps; the four big yellow INCISORS -- two upper, two longer lower -- standing OUTSIDE the lips (the lips close
# behind them, so it digs with its teeth and keeps the earth out of its mouth); a thin 3.5 cm tail; a few long tactile
# hairs on the face and body. Coats: pink (the usual), grey-pink (an older worker), the queen (longer, 1.25x).
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from l3lib import build_quad, check, face
from slib import ell, cone, paint, horn, add, nrm, mul, lerp, whiskers

def trad(t): return 0.0011 + 0.0016 * (1 - t) ** 1.3
P = {
    "rear": [-0.026, 0.0175, 0.032, 0.0142, 0.0158], "front": [0.022, 0.0172, 0.027, 0.0135, 0.0148],
    "hind": [-0.032, 0.0185, 0.0125, 0.0026], "fore": [0.03, 0.018, 0.0115, 0.0026],
    "radii": [0.0045, 0.0028, 0.0018], "foot": [0.0052, 0.0016, 0.0032], "ankle": 0.0022, "hfoot": 1.5, "hfootW": 0.95, "fpaw": 1.0,
    "H": [0.053, 0.0185], "N": [0.0745, 0.0155], "nr": 0.0018,
    "skull": [0.0145, 0.0106, 0.0128], "snout": [0.0082, 0.0062], "cheek": [0.009, 0.0075, 0.0085], "ckc": [0.003, -0.003, 0.006],
    "eye": [0.0625, 0.0212, 0.0075, 0.00085], "sink": 0.7, "socket": 1.0,
    "ear": {"rig": [0.048, 0.024, 0.011, 0.046, 0.027, 0.013, 0.002, 0.001]},
    "tail": {"phi": 182, "turn": 10, "len": 0.035, "r": [0.0027, 0.0011], "rad": trad, "start": [-0.056, 0.019], "pts": 14, "end": "point",
             "k": 0.0012, "kc": 0.0004},
    "tl": 0, "headForm": False, "headTurn": 22, "shy": 5,
    "whisk": {"len": [0.008, 0.014], "rows": 2, "per": 3, "r": 0.00012},
    "ftoes": {"n": 5, "L": 0.0028, "r": 0.0006, "color": "@foot"}, "htoes": {"n": 5, "L": 0.0032, "r": 0.0007, "color": "@foot"},
    "trunk": [
        ell("rump", [-0.03, 0.0172, 0], [0.03, 0.0148, 0.0162], "@body", k=0.01),
        ell("loin", [-0.004, 0.0176, 0], [0.031, 0.0146, 0.0158], "@body", k=0.01),
        ell("chest", [0.024, 0.0168, 0], [0.026, 0.0136, 0.0148], "@body", k=0.009),
        ell("belly", [-0.002, 0.0072, 0], [0.05, 0.006, 0.0128], "@belly", k=0.006, kc=0.003),
    ],
    "drop": ("bridge", "lip"),
    "set": {"neck": {"r": [0.0145, 0.0128, 0.014]}, "throat": {"r": [0.012, 0.008, 0.011]}, "skull": {"c": [0.0515, 0.0195, 0]},
            "jaw": {"color": "@body"}, "lip": {"color": "@lipC"}, "whiskerPad": {"color": "@body"}, "snout": {"color": "@body"}},
}
cols = {"body": "#d8a49a", "front": "#d8a49a", "head": "#d6a298", "cheek": "#d6a298", "belly": "#e2b4aa", "muzzle": "#d6a298", "pad": "#d6a298",
        "chin": "#d4a096", "nose": "#c88a84", "lipC": "#c88e88", "leg": "#d6a298", "foot": "#e4b2a8", "hand": "#e4b2a8", "tail": "#d4a098",
        "lid": "#7a4a44", "eye": "#140a0a", "whisker": "#e6d8cc", "tooth": "#e8c068", "fold": "#c48e86", "foldL": "#e4b8ae"}

def extra(J, R, eyes):
    S = []
    N = [P["N"][0], P["N"][1], 0.0]
    # THE INCISORS outside the lips: two upper chisels down-forward from under the nose, two longer lower ones up-forward
    for z in (0.0011,):
        tip = add(N, [0.002, -0.0075, z])
        a = add(N, [-0.0022, -0.0042, z]); b = add(tip, [0, 0.0004, 0])
        S += [horn("toothU", [a + [0.00085], lerp(a, b, 0.55) + [0.0007], b + [0.0003]], "@tooth", "head")]
        a = add(N, [-0.0032, -0.0088, z]); b = add(tip, [0.0006, -0.0004, 0])
        S += [horn("toothL", [a + [0.00075], lerp(a, b, 0.55) + [0.00065], b + [0.0003]], "@tooth", "head")]
    # the lips closed BEHIND the teeth: a fold of pink skin round them
    S += [ell("lipFold", add(N, [-0.0058, -0.0062, 0]), [0.0035, 0.003, 0.0056], "@lipC", k=0.0015, kc=0.0007, bone="head")]
    # the WRINKLES: loose skin in rings round the trunk and neck (darker creases, each with a pale ridge in front of it)
    import random
    rng = random.Random(7)
    x = -0.052
    i = 0
    while x < 0.045:
        tilt = rng.uniform(-10, 10)
        S += [paint(f"fold{i}", [x, 0.017, 0], [rng.uniform(0.0004, 0.0008), 0.0168, 0.0182], "@fold", 0.0012, rot=[0, 0, tilt]),
              paint(f"ridge{i}", [x + 0.0022, 0.017, 0], [0.0009, 0.0168, 0.0182], "@foldL", 0.0011, rot=[0, 0, tilt])]
        x += rng.uniform(0.0065, 0.0095); i += 1
    for j, (dx, tl) in enumerate(((0.0, -15), (0.006, 10))):
        S += [paint(f"neckFold{j}", [0.042 + dx, 0.0175, 0], [0.0007, 0.0145, 0.0158], "@fold", 0.0009, rot=[0, 0, tl])]
    # a few long tactile hairs along the flanks
    S += [whiskers([0.0, 0.026, 0.012], [0.007, 0.01], "@whisker", rows=1, per=3, r=0.0001, id="bodyHairs", normal=(0, 0.6, 1))]
    return S

coats = [{"name": "pink"}, {"name": "pink"},
         {"name": "grey-pink", "body": "#c49c94", "front": "#c49c94", "head": "#c29a92", "cheek": "#c29a92", "belly": "#d0aca4", "tail": "#c09890"},
         {"name": "queen", "scale": 1.25}]
about = ("THE NAKED MOLE-RAT (Heterocephalus glaber; 2026-12-21, code/tools/creaturegen/rework/living3/naked_mole_rat.py, small/slib.py's "
         "quadruped template): a 9 cm pink-grey sausage, near hairless, its loose skin in wrinkles and folds round the body; short "
         "splayed legs and big pink feet; a broad flat head with pinhead eyes and no ear flaps; four big yellow incisors standing "
         "OUTSIDE the lips (the lips close behind them); a thin 3.5 cm tail; a few long tactile hairs. A colony burrower of the "
         "East African dry savanna (Ethiopia, Somalia, Kenya). Coats: pink, grey-pink, queen (1.25x)")
build_quad("naked-mole-rat", P, cols, extra, about, coats=coats, shade={"back": 0.96, "belly": 1.04, "on": "@body"},
           mesh={"tris": [5000, 1300], "focus": {"head": 7}})
check("creatures/mammals/naked-mole-rat")
if "--shot" in sys.argv: face("creatures/mammals/naked-mole-rat", "naked-mole-rat", 0.07, 0.016, 0.045, views="side,q", look=(1.6, 0.4, 1.0))
