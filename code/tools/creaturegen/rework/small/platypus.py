# THE PLATYPUS (2026-11-21, rework/small/platypus.py): an egg-laying river mammal -- 40 cm and a 13 cm tail; a long,
# LOW, flattened body in dense brown fur, paler and silvery beneath; the head small and flat, running straight into a
# broad, flat, soft DUCK'S BILL (6 cm, grey-black, the upper jaw overhanging the lower, the nostrils near its tip and
# a fold of bare skin -- the shield -- standing up round its base where the fur stops); small eyes high in a furrow,
# no ear flaps; SPRAWLED short legs, the forefeet webbed past the claws into paddles, the hind feet half-webbed, turned
# out and back, the male's spur at the ankle; a broad flat furred BEAVER'S TAIL. Coats: brown, dark, golden-brown.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.06, 0.058, 0.1, 0.045, 0.072], "front": [0.06, 0.056, 0.08, 0.042, 0.064],
    "hind": [-0.1, 0.044, 0.31, 0.008], "fore": [0.07, 0.042, 0.29, 0.008],
    "radii": [0.012, 0.01, 0.008], "foot": [0.024, 0.006, 0.02], "hfoot": 1.0, "fpaw": 1.0,
    "H": [0.148, 0.066], "N": [0.258, 0.05], "nr": 0.006,
    "skull": [0.042, 0.032, 0.038], "snout": [0.02, 0.01], "cheek": [0.024, 0.02, 0.022], "ckc": [0.008, -0.01, 0.018],
    "eye": [0.172, 0.079, 0.027, 0.0033], "sink": 0.55, "socket": 1.3,
    "ear": {"rig": [0.135, 0.09, 0.03, 0.13, 0.1, 0.035, 0.008, 0.005]},
    "tail": {"phi": 184, "turn": 6, "len": 0.12, "r": [0.02, 0.012], "start": [-0.145, 0.056]},
    "tl": 0, "headForm": False, "headTurn": 24, "shy": 7,
    "ftoes": {"n": 0}, "htoes": {"n": 0}, "hair": 0.5,
    "trunk": [
        ell("rump", [-0.06, 0.058, 0], [0.1, 0.045, 0.072], "@body", k=0.02),
        ell("loin", [0.0, 0.06, 0], [0.08, 0.044, 0.07], "@body", k=0.02),
        ell("chest", [0.065, 0.056, 0], [0.075, 0.041, 0.062], "@front", k=0.02),
        ell("belly", [-0.0, 0.03, 0], [0.13, 0.02, 0.058], "@belly", k=0.014, kc=0.006),
    ],
    "drop": ("snout", "bridge", "whiskerPad", "lip", "jaw", "noseTip", "paw", "hfoot", "arm", "forearm", "thigh", "shin", "tail"),
    "set": {"skull": {"c": [0.146, 0.068, 0], "r": [0.046, 0.03, 0.038]}, "neck": {"r": [0.05, 0.036, 0.052]},
            "throat": {"r": [0.04, 0.022, 0.034]}},
}
cols = {"body": "#5a3c28", "front": "#5c3e2a", "head": "#563a26", "cheek": "#5c3e2a", "belly": "#b49474", "leg": "#4e3626", "foot": "#4a3c34",
        "web": "#5a4a42", "claw": "#d8c8ae", "bill": "#3c3a3e", "billU": "#4a4648", "nose": "#1e1c1e", "lid": "#1a1410", "eye": "#0a0606",
        "tail": "#4e3424", "muzzle": "#563a26", "chin": "#b49474", "pad": "#563a26", "spur": "#e0d4c0", "groove": "#b49474"}
def extra(J, R, eyes):
    S = []
    # THE BILL: the head runs straight into it -- the upper jaw a broad flat soft plate overhanging the narrower lower,
    # a rounded end, two nostrils near its tip on top; round its base the SHIELD, a fold of bare skin standing up
    S += [ell("billBase", [0.188, 0.062, 0], [0.03, 0.016, 0.03], "@bill", k=0.01, kc=0.002, bone="head"),
          ell("bill", [0.222, 0.056, 0], [0.042, 0.0072, 0.0285], "@bill", k=0.006, kc=0.0015, rot=[0, 0, -5], bone="head"),
          ell("billLo", [0.212, 0.045, 0], [0.036, 0.0055, 0.021], "@billU", k=0.004, kc=0.0015, rot=[0, 0, -3], bone="head"),
          ell("shield", [0.178, 0.068, 0], [0.006, 0.021, 0.037], "@bill", k=0.005, kc=0.0015, rot=[0, 0, 12], bone="head"),
          ell("nostril", [0.246, 0.0605, 0.0045], [0.0028, 0.0024, 0.0018], "@nose", k=0.001, bone="head", op="sub", mirror=True),
          # the eye furrow: a pale stripe the eye and the ear opening sit in
          paint("groove", [0.168, 0.078, 0.027], [0.016, 0.004, 0.012], "@groove", 0.002, bone="head", mirror=True, rot=[0, 0, -5])]
    # THE SPRAWL: the upper limb runs OUT SIDEWAYS from the flank to the elbow / knee, the lower limb down to the foot
    for side, (u, l, f, z0, x0) in (("F", ("legFLu", "legFLl", "footFL", 0.045, 0.0)), ("H", ("legHLu", "legHLl", "footHL", 0.05, 0.01))):
        A, Q = J[u], J[f]
        S += [cone(f"limb{side}", [A[0] + x0, A[1] + 0.004, z0], [A[0], A[1] - 0.004, A[2]], 0.017, 0.012, "@leg", k=0.012, bone=u, mirror=True, hair=0.5),
              cone(f"lower{side}", [A[0], A[1] - 0.004, A[2]], [Q[0], 0.012, Q[2]], 0.0115, 0.009, "@leg", k=0.007, bone=l, mirror=True, hair=0.5)]
    Qf, Qh = J["footFL"], J["footHL"]
    # the FOREFOOT: a paddle -- the web spread past the claws, turned out
    S += [ell("hand", [Qf[0] + 0.004, 0.008, Qf[2] + 0.002], [0.016, 0.007, 0.014], "@foot", k=0.005, bone="footFL", mirror=True),
          ell("webF", [Qf[0] + 0.024, 0.004, Qf[2] + 0.008], [0.022, 0.0025, 0.024], "@web", k=0.004, kc=0.0015, bone="footFL", mirror=True, rot=[0, -20, 0])]
    for i in range(5):
        t = (i - 2) / 2
        a = [Qf[0] + 0.018 - abs(t) * 0.004, 0.006, Qf[2] + 0.006 + t * 0.012]
        d = nrm([1.0, -0.05, 0.35 + t * 0.35])
        S += [horn(f"fclaw{i}", [add(a, mul(d, -0.003)) + [0.0022], add(a, mul(d, 0.006)) + [0.0018], add(add(a, mul(d, 0.013)), [0, -0.002, 0]) + [0.0]], "@claw", "footFL")]
    # the HIND FOOT turned out and back, half-webbed, clawed; the spur at the ankle
    S += [ell("hfootB", [Qh[0] - 0.008, 0.008, Qh[2] + 0.008], [0.022, 0.0065, 0.014], "@foot", k=0.005, bone="footHL", mirror=True, rot=[0, 40, 0]),
          ell("webH", [Qh[0] - 0.022, 0.0045, Qh[2] + 0.018], [0.018, 0.0025, 0.018], "@web", k=0.004, kc=0.0015, bone="footHL", mirror=True, rot=[0, 40, 0])]
    for i in range(5):
        t = (i - 2) / 2
        a = [Qh[0] - 0.026 + abs(t) * 0.004, 0.006, Qh[2] + 0.02 + t * 0.011]
        d = nrm([-0.7, -0.05, 0.75 + t * 0.3])
        S += [horn(f"hclaw{i}", [add(a, mul(d, -0.003)) + [0.002], add(a, mul(d, 0.005)) + [0.0017], add(add(a, mul(d, 0.012)), [0, -0.002, 0]) + [0.0]], "@claw", "footHL")]
    S += [horn("spur", [[Qh[0] + 0.004, 0.02, Qh[2] - 0.004, 0.002], [Qh[0] - 0.004, 0.018, Qh[2] - 0.012, 0.0014], [Qh[0] - 0.008, 0.015, Qh[2] - 0.018, 0.0]], "@spur", "legHLl")]
    # THE TAIL: broad and flat, furred -- the beaver's paddle in fur, held flat behind
    T = R["tail"]; tp = tail_pts(T, 4, lambda t: 0)
    S += [ell("tailRoot", [-0.135, 0.054, 0], [0.04, 0.03, 0.055], "@body", k=0.02, bone="tail"),
          ell("paddle", [tp[2][0] - 0.005, tp[2][1] - 0.004, 0], [0.075, 0.015, 0.056], "@tail", k=0.02, kc=0.006, bone="tail", rot=[0, 0, 3], hair=0.6),
          ell("paddleTip", [tp[3][0] - 0.01, tp[3][1] - 0.006, 0], [0.045, 0.011, 0.042], "@tail", k=0.02, kc=0.006, bone=tail_bones(T)[-1], hair=0.6)]
    return S
coats = [{"name": "brown"}, {"name": "brown"},
         {"name": "dark", "body": "#3a2618", "front": "#3c281a", "head": "#382618", "cheek": "#3c281a", "tail": "#33221a", "leg": "#33241a", "belly": "#8a7058"},
         {"name": "golden-brown", "body": "#7a5432", "front": "#7c5634", "head": "#765230", "cheek": "#7c5634", "tail": "#6a4a2e", "leg": "#6a4a30", "belly": "#d0b088"}]
about = ("a PLATYPUS (2026-11-21, code/tools/creaturegen/rework/small/platypus.py, slib.py's quadruped template): 40 cm and a 13 cm tail; "
         "a long low flattened body in dense brown fur, silvery-buff beneath; a small flat head running straight into a broad flat "
         "soft duck's bill, grey-black, the upper overhanging the lower, nostrils near the tip, the bare shield standing up round "
         "its base; small eyes in a pale furrow, no ear flaps; sprawled short legs (the upper limbs out sideways), the forefeet "
         "webbed past the claws into paddles, the hind feet half-webbed, turned out and back, the spur at the ankle; a broad flat "
         "furred beaver's tail. Coats: brown, dark, golden-brown")
build_quad("platypus", P, cols, extra, about, coats=coats, extra={"shore": True}, shade={"back": 0.92, "belly": 1.1, "on": "@body"},
           mesh={"tris": [5200, 1500], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
if "--shot" in sys.argv: shot("platypus")
