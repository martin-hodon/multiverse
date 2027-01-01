# THE SHORT-BEAKED ECHIDNA (2026-11-21, rework/small/echidna.py): an egg-laying mammal, not a big hedgehog -- 35 cm, a
# low broad DOME of a body covered in long stout SPINES, cream-yellow with black tips, with dark brown fur between
# them; no neck: the small head sinks into the front of the dome and runs out into a long, thin, naked TUBE of a snout
# (7 cm), dark and slightly down-curved, a tiny mouth at its end; tiny eyes, no ear flaps; short, very strong legs
# sprawled out to the sides, the forefeet broad spades with five flat claws, the HIND FEET TURNED BACKWARD with long
# grooming claws; a stub of a tail. It waddles. Coats: the mainland echidna, the Tasmanian (thick fur nearly hiding
# the spines), a pale-spined one.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.06, 0.1, 0.13, 0.085, 0.12], "front": [0.06, 0.095, 0.1, 0.075, 0.1],
    "hind": [-0.1, 0.072, 0.2, 0.026], "fore": [0.075, 0.068, 0.19, 0.024],
    "radii": [0.026, 0.019, 0.015], "foot": [0.028, 0.009, 0.022], "hfoot": 1.3, "hfootW": 1.0, "fpaw": 1.0,
    "H": [0.15, 0.08], "N": [0.272, 0.036], "nr": 0.0055,
    "skull": [0.05, 0.042, 0.046], "snout": [0.016, 0.0075],
    "eye": [0.178, 0.094, 0.03, 0.0045], "sink": 0.6, "socket": 1.25,
    "ear": {"rig": [0.135, 0.115, 0.035, 0.13, 0.125, 0.04, 0.008, 0.005]},
    "tl": 0, "headForm": False, "headTurn": 20, "shy": 5,
    "ftoes": {"n": 0}, "htoes": {"n": 0},
    "trunk": [
        ell("dome", [-0.01, 0.11, 0], [0.19, 0.095, 0.13], "@body", k=0.03, coat=1.0, hair=0.5),
        ell("domeR", [-0.09, 0.105, 0], [0.11, 0.085, 0.12], "@body", k=0.03, coat=1.0, hair=0.5),
        ell("shoulder", [0.08, 0.1, 0], [0.09, 0.075, 0.105], "@body", k=0.03, coat=1.0, hair=0.5),
        ell("belly", [-0.01, 0.055, 0], [0.17, 0.035, 0.11], "@belly", k=0.025, kc=0.01, hair=0.6),
    ],
    "drop": ("snout", "bridge", "whiskerPad", "lip", "jaw", "noseTip", "neck", "throat", "cheek", "paw", "hfoot", "arm", "forearm", "thigh", "shin"),
    "set": {"skull": {"c": [0.15, 0.084, 0], "r": [0.055, 0.045, 0.05], "coat": 0.75, "hair": 0.5},
            "arm": {"color": "@leg"}, "thigh": {"color": "@leg", "coat": 0.7}},
}
cols = {"body": "#3a2c22", "front": "#3a2c22", "head": "#3a2c22", "belly": "#4a3a2e", "leg": "#34281f", "foot": "#2a221c", "hand": "#2a221c",
        "snout": "#1e1a18", "nose": "#141210", "claw": "#cfc2a8", "lid": "#141010", "eye": "#0a0606", "muzzle": "#2a221c", "chin": "#2a221c",
        "pad": "#2a221c", "cheek": "#3a2c22", "tail": "#3a2c22"}
def extra(J, R, eyes):
    S = []
    # THE SNOUT: a thin naked tube out of the furred face, a little down-curved, the mouth a slit at its end
    S += [{"id": "beak", "type": "tube", "bone": "head", "pts": [[0.172, 0.078, 0, 0.026], [0.2, 0.068, 0, 0.0155], [0.23, 0.056, 0, 0.0108],
                                                                 [0.255, 0.045, 0, 0.0088], [0.272, 0.036, 0, 0.0074]], "k": 0.01, "kc": 0.004, "color": "@snout", "wet": 0.15},
          ell("face", [0.175, 0.077, 0], [0.03, 0.03, 0.034], "@head", k=0.015, bone="head", hair=0.6),
          ell("mouth", [0.274, 0.031, 0], [0.004, 0.0012, 0.0035], "@nose", k=0.001, bone="head", op="sub"),
          ell("nostrils", [0.276, 0.04, 0], [0.003, 0.003, 0.004], "@nose", k=0.002, kc=0.001, bone="head", wet=0.4)]
    # THE LEGS: sprawled -- the upper limb out sideways from the body to the elbow/knee, then down to a broad foot
    for side, (u, l, f, z0) in (("F", ("legFLu", "legFLl", "footFL", 0.055)), ("H", ("legHLu", "legHLl", "footHL", 0.065))):
        A, K, Q = J[u], J[l], J[f]
        S += [cone(f"limb{side}", [A[0] - 0.005, A[1] + 0.01, z0], [A[0], A[1] - 0.005, A[2]], 0.03, 0.022, "@leg", k=0.02, bone=u, mirror=True, hair=0.5),
              cone(f"lower{side}", [A[0], A[1] - 0.005, A[2]], [Q[0], 0.018, Q[2]], 0.021, 0.016, "@leg", k=0.012, bone=l, mirror=True, hair=0.5)]
    Qf, Qh = J["footFL"], J["footHL"]
    # the FOREFOOT: a broad spade pointing forward-out, five flat claws
    S += [ell("hand", [Qf[0] + 0.008, 0.011, Qf[2] + 0.004], [0.026, 0.01, 0.024], "@foot", k=0.008, bone="footFL", mirror=True, rot=[0, -15, 0])]
    for i in range(5):
        t = (i - 2) / 2
        a = [Qf[0] + 0.026 - abs(t) * 0.006, 0.008, Qf[2] + 0.004 + t * 0.017]
        d = nrm([1.0, 0, 0.25 + t * 0.3])
        S += [horn(f"fclaw{i}", [add(a, mul(d, -0.006)) + [0.0042, 0.5], add(a, mul(d, 0.006)) + [0.0036, 0.5], add(add(a, mul(d, 0.02)), [0, -0.005, 0]) + [0.0]],
                   "@claw", "footFL", aspect=0.5, flat=0.4)]
    # the HIND FOOT turned backward: the sole pointing back and out, long curved grooming claws
    S += [ell("hfootB", [Qh[0] - 0.012, 0.011, Qh[2] + 0.006], [0.03, 0.01, 0.022], "@foot", k=0.008, bone="footHL", mirror=True, rot=[0, 25, 0])]
    for i in range(3):
        t = (i - 1)
        a = [Qh[0] - 0.035 - abs(t) * 0.004, 0.009, Qh[2] + 0.012 + t * 0.012]
        d = nrm([-1.0, 0, 0.5 + t * 0.25]); L = 0.03 if i == 1 else 0.022
        S += [horn(f"hclaw{i}", [add(a, mul(d, -0.006)) + [0.0035], add(a, mul(d, L * 0.45)) + [0.003], add(add(a, mul(d, L)), [0, -0.006, 0]) + [0.0]], "@claw", "footHL")]
    S += [ell("tailStub", [-0.235, 0.085, 0], [0.025, 0.018, 0.022], "@body", k=0.015, hair=0.5, coat=0.6)]
    return S
coat = {"gap": 0.0105, "len": 0.05, "r": 0.0034, "sides": 3, "lean": 0.62, "vary": 0.22, "skirt": -0.25, "drop": 0.35, "face": 0.5, "rise": 0.9,
        "base": "#e4d4a8", "tip": "#14100c", "dark": 0.0, "hold": 0.5, "bands": [[0.68, "#e8d8ac"], [0.72, "#14100c"]]}
coats = [{"name": "mainland"}, {"name": "mainland"},
         {"name": "Tasmanian", "body": "#4a3626", "front": "#4a3626", "head": "#4a3626", "leg": "#3e2e22", "belly": "#5a4432"},
         {"name": "pale", "body": "#5a4636", "front": "#5a4636", "head": "#5a4636", "belly": "#6a5444"}]
about = ("a SHORT-BEAKED ECHIDNA (2026-11-21, code/tools/creaturegen/rework/small/echidna.py, slib.py's quadruped template, the porcupine's "
         "kind of quill coat): 35 cm, a low broad dome covered in long stout spines, cream-yellow with black tips, dark brown fur "
         "between; no neck, the small furred head running out into a long thin naked tube of a snout (7 cm), dark, a little "
         "down-curved, a slit of a mouth at its end; tiny eyes, no ear flaps; short strong legs sprawled to the sides, the "
         "forefeet broad spades with five flat claws, the hind feet turned backward with long grooming claws; a stub of a tail")
build_quad("echidna", P, cols, extra, about, coats=coats, shade={"back": 1.0, "belly": 1.1, "on": "@body"}, scx={"coat": coat},
           mesh={"tris": [4600, 1500], "focus": {"head": 5, "footFL": 2, "footHL": 2}})
if "--shot" in sys.argv: shot("echidna")
