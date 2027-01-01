# THE BROWN-THROATED THREE-TOED SLOTH (2026-11-21, rework/bigmam/sloth.py): 58 cm, 4 kg. What makes it the sloth:
# a small ROUND head on a short neck, a flat pale FACE with a DARK EYE MASK running back from each small eye, a dark
# button nose and a faint upturned mouth (the "smile"), no ear flaps showing; a shaggy coat of long coarse grey-brown
# hair with a greenish cast (the algae), parted along the back and hanging down the flanks, a brown throat; ARMS far
# longer than the legs, every limb ending in THREE long CURVED HOOK CLAWS (8 cm in front); a stub of a tail.
# Hanging under a branch is not something the rig can do (its legs stand on the ground), so it is in its slow GROUND
# CRAWL: the belly low, the limbs SPRAWLED -- upper arm out sideways, elbow high and wide, the forearm reaching forward
# and down -- the long claws curled into the ground ahead, the head raised. Written whole on bigA_lib's template.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bigA_lib import *

H, N = [0.315, 0.245], [0.37, 0.228]
SHAG = dict(pat="shag", fleece={"amp": 0.008, "size": 0.022}, hair=0.9)
P = {
    "rear": [-0.1, 0.17, 0.145, 0.105, 0.125], "front": [0.07, 0.175, 0.14, 0.105, 0.125],
    "hind": [-0.15, 0.12, 0.2, 0.05], "fore": [0.14, 0.13, 0.2, 0.055],
    "radii": [0.03, 0.022, 0.018], "foot": [0.03, 0.012, 0.024], "hfoot": 1.0, "hfootW": 1.0, "fpaw": 1.0,
    "neck": [0.2, 0.19, 0, 0.28, 0.235, 0, 0.065, 0.055],
    "H": H, "N": N, "nr": 0.011,
    "skull": [0.058, 0.055, 0.06], "snout": [0.03, 0.022], "snA": [0.02, -0.012],
    "eye": [0.358, 0.262, 0.03, 0.0055], "sink": 0.6, "socket": 1.1,
    "ear": {"rig": [0.3, 0.27, 0.05, 0.3, 0.28, 0.055, 0.006, 0.004]},
    "tl": 0, "headForm": False, "headTurn": 25, "shy": 2,
    "tail": {"start": [-0.24, 0.17], "phi": 200, "turn": 10, "len": 0.035, "r": [0.02, 0.01], "n": 2, "sway": 4, "speed": 0.3, "pts": 6, "end": None},
    "ftoes": {"n": 0}, "htoes": {"n": 0},
    "trunk": [
        ell("rump", [-0.1, 0.17, 0], [0.145, 0.105, 0.125], "@body", k=0.05, frame="body", **SHAG),
        ell("chest", [0.07, 0.175, 0], [0.14, 0.105, 0.125], "@body", k=0.05, frame="body", **SHAG),
        ell("back", [-0.02, 0.21, 0], [0.19, 0.08, 0.105], "@back", k=0.05, frame="body", **SHAG),
        ell("belly", [-0.02, 0.12, 0], [0.17, 0.06, 0.1], "@belly", k=0.04, kc=0.02, hair=0.9, fleece={"amp": 0.006, "size": 0.02}),
    ],
    "drop": ("whiskerPad", "lip", "cheek", "arm", "forearm", "paw", "thigh", "shin", "hfoot", "bridge"),
    "set": {"skull": {"color": "@head", "fleece": {"amp": 0.004, "size": 0.014}, "hair": 0.8, "c": [0.305, 0.25, 0]},
            "snout": {"color": "@face"}, "jaw": {"color": "@face"}, "noseTip": {"color": "@nose"},
            "neck": {"color": "@body", "pat": "shag", "fleece": {"amp": 0.006, "size": 0.018}, "hair": 0.9},
            "throat": {"color": "@throat", "hair": 0.9}, "tail": {"color": "@body"}},
}
cols = {"body": "#857a62", "back": "#7a7258", "belly": "#7a6a52", "head": "#9a8e74", "face": "#d6cab0", "mask": "#2e221a",
        "throat": "#6a4a30", "nose": "#241c18", "leg": "#857a62", "foot": "#5a4c3c", "hand": "#5a4c3c", "claw": "#cfc2a6",
        "lid": "#1a1410", "eye": "#0a0605", "muzzle": "#d6cab0", "chin": "#d6cab0", "pad": "#d6cab0", "cheek": "#d6cab0",
        "tail": "#857a62", "tooth": "#e8e0d0", "ear": "#857a62", "earIn": "#5a4c3c", "front": "#857a62", "mouth": "#3a2a22"}

def limb(pre, J, upB, loB, ftB, sh, elbow, wrist, r, n_claw, clawL, fwd, loOnFoot=False):
    """a SPRAWLED limb: from the shoulder (hip) out sideways to a high wide elbow (knee), then forward and down to the
    hand on the ground, three long hook claws curled from its end into the ground ahead.
    (2026-12-19 motion review: loOnFoot -- the forearm on the FOOT's bone, as the hand is. The rig's lower bone is a
    short upright stub under the elbow; the drawn forearm reaches 19 cm forward of it, so turned with that stub through
    a stride its far end swung far off the hand, which rides the level foot: the claws stood free by the elbow and a
    sliver of skin stretched down to the ground. On the foot bone the forearm and hand move as one, carried by the stride)"""
    S = [cone(f"{pre}Up", sh, elbow, r[0], r[1], "@leg", k=r[1] * 0.8, bone=upB, mirror=True, **SHAG),
         cone(f"{pre}Lo", elbow, wrist, r[1], r[2], "@leg", k=r[2] * 0.6, bone=ftB if loOnFoot else loB, mirror=True, pat="shag", fleece={"amp": 0.006, "size": 0.016}, hair=0.9),
         ell(f"{pre}Hand", add(wrist, [0.012, -0.004, 0]), [r[2] * 1.3, r[2] * 0.8, r[2] * 1.1], "@foot", k=r[2] * 0.5, bone=ftB, mirror=True, hair=0.8)]
    for i in range(n_claw):
        t = i - (n_claw - 1) / 2
        a = add(wrist, [r[2] * 1.1, -0.002, t * r[2] * 0.6])
        d = nrm([fwd[0], 0.0, fwd[2] + t * 0.12])
        L = clawL * (1 - 0.12 * abs(t))
        p1 = add(a, mul(d, L * 0.35)); p1[1] += L * 0.18
        p2 = add(a, mul(d, L * 0.75)); p2[1] += L * 0.05
        p3 = add(a, mul(d, L * 0.92)); p3[1] = max(0.004, a[1] - L * 0.3)
        S += [horn(f"{pre}Claw{i}", [add(a, mul(d, -0.006)) + [0.0042], a + [0.0038], p1 + [0.003], p2 + [0.002], p3 + [0.0]], "@claw", ftB,
                   aspect=1.5, up=[0, 1, 0], fair={"r": 0.002, "skin": 0.2})]
    return S

def extra(J, R, eyes):
    S = []
    F, Wf = J["legFLu"], J["footFL"]; Hh, Wh = J["legHLu"], J["footHL"]
    # the ARMS: long -- out to the elbow 22 cm from the midline, forward to the hand 12 cm ahead of the shoulder
    S += limb("arm", J, "legFLu", "legFLl", "footFL", [F[0], F[1] + 0.01, 0.07], [F[0] + 0.05, 0.165, 0.215], [Wf[0] + 0.19, 0.03, 0.2],
              [0.034, 0.024, 0.018], 3, 0.08, [1.0, 0, 0.15], loOnFoot=True)
    # the LEGS: shorter, the knee out and back, the foot planted wide beside the rump
    S += limb("leg", J, "legHLu", "legHLl", "footHL", [Hh[0], Hh[1] + 0.02, 0.08], [Hh[0] - 0.01, 0.12, 0.175], [Wh[0] + 0.02, 0.03, 0.16],
              [0.042, 0.028, 0.02], 3, 0.055, [1.0, 0, 0.35])
    # THE FACE: a flat pale disc round the eyes and snout, the dark mask from each eye back toward where the ear would be,
    # a pale brow over it, a dark button nose, the small upturned mouth
    S += [ell("faceDisc", [0.332, 0.247, 0], [0.03, 0.05, 0.054], "@face", k=0.02, kc=0.008, bone="head", hair=0.4),
          paint("mask", [0.33, 0.258, 0.042], [0.042, 0.011, 0.024], "@mask", kc=0.004, bone="head", rot=[0, -20, -6], mirror=True),
          paint("brow", [0.34, 0.285, 0.022], [0.02, 0.012, 0.03], "@face", kc=0.006, bone="head", mirror=True),
          ell("button", [0.373, 0.233, 0], [0.008, 0.009, 0.012], "@nose", k=0.005, kc=0.002, bone="head", wet=0.3),
          paint("smile", [0.364, 0.21, 0.0], [0.006, 0.0025, 0.016], "@mouth", kc=0.0015, bone="head", rot=[0, 0, 8])]
    # the crown's hair, a fringe falling over the forehead's top, darker; and the long hair down the flanks
    S += [ell("crownHair", [0.3, 0.285, 0], [0.05, 0.03, 0.055], "@head", k=0.02, bone="head", fleece={"amp": 0.005, "size": 0.014}, hair=0.9, pat="shag"),
          ell("flank", [-0.02, 0.15, 0.09], [0.17, 0.06, 0.05], "@body", k=0.04, mirror=True, frame="body", **SHAG)]
    return S

coats = [{"name": "grey-brown"},
         {"name": "green with algae", "body": "#76785a", "back": "#6a7050", "belly": "#6e6a4e", "head": "#8e8c70"},
         {"name": "pale", "body": "#a0947a", "back": "#968a6e", "belly": "#8e7e64", "head": "#b0a488"}]
about = ("a BROWN-THROATED THREE-TOED SLOTH (2026-11-21, code/tools/creaturegen/rework/bigmam/sloth.py, on bigA_lib's quadruped "
         "template -- no longer a scaled orangutan): 58 cm; a small round head, a flat pale face with a dark mask back from each "
         "small eye, a dark button nose, a faint upturned mouth, no ear flaps showing; shaggy coarse grey-brown hair with a "
         "greenish cast, a brown throat; arms far longer than the legs, three long curved hook claws on every limb; a stub "
         "tail. Hanging is beyond the rig, so it is in its slow ground crawl: belly low, limbs sprawled, elbows high and wide, "
         "the claws hooked into the ground ahead. Coats: grey-brown, green with algae, pale")
build_quad("sloth", P, cols, extra, about, coats=coats, shade={"back": 0.92, "belly": 1.0, "on": "@body"},
           mesh={"tris": [6000, 1800], "focus": {"head": 6, "footFL": 2, "footHL": 2}},
           extra={"gaits": {"walk": {"stride": 0.06, "lift": 0.025, "bob": 0.005}}})
if "--shot" in sys.argv: shot("sloth")
