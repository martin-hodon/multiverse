# CHALICOTHERIUM / ANISODON grande (2026-12-21): EXTINCT -- a clawed odd-toed ungulate (a relative of horses and rhinos) of
# Miocene Europe and Asia, ~15-5 million years ago: ~1.8-2 m at the shoulder, ~2.6 m long. A HORSE-LIKE HEAD on a fairly
# long neck; LONG forelimbs and SHORT hind legs, so the back slopes steeply down from high shoulders to low hips (like a
# gorilla's); the hands walked on their KNUCKLES with the big hooked CLAWS curled in and up off the ground; the hind feet
# three-toed with small claws; a short tail; short brown hair.
# Built on ilib.py's quadruped template (build_quad), like the megatherium.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ilib import *

NAME = "chalicotherium"
P = {
    "rear": [-0.66, 1.24, 0.6, 0.42, 0.5], "front": [0.58, 1.78, 0.6, 0.56, 0.5],
    "hind": [-0.76, 1.1, 0.36, 0.52], "fore": [0.74, 1.68, 0.4, 0.88],
    "radii": [0.16, 0.115, 0.095], "foot": [0.2, 0.08, 0.13], "hfoot": 0.9, "hfootW": 0.85, "fpaw": 1.0,
    "neck": [0.82, 2.04, 0, 1.62, 2.58, 0, 0.32, 0.2],
    "H": [1.8, 2.62], "N": [2.4, 2.24], "nr": 0.065,
    "skull": [0.22, 0.17, 0.14], "snout": [0.14, 0.11], "cheek": [0.17, 0.14, 0.09], "ckc": [0.08, -0.1, 0.06],
    "snA": [0.06, -0.06], "skc": [-0.02, 0.03],
    "eye": [1.92, 2.63, 0.12, 0.024], "sink": 0.55, "socket": 1.12,
    "ear": {"rig": [1.72, 2.76, 0.09, 1.7, 2.88, 0.14, 0.05, 0.02], "L": 0.15, "W": 0.055, "up": [-0.25, 0.9, 0.4],
            "face": [0.7, 0.1, 0.7], "thick": 0.006, "cup": 0.55, "tipness": 0.5, "off": [0.0, -0.01, -0.01], "rootHalf": 0.85},
    "tl": 0, "headForm": "rodent", "headTurn": 20, "shy": 2,
    "hair": 0.06, "kb": 0.5, "fleg": 1.0, "thigh": 0.85, "neckZ": 0.9,
    "trunk": [
        ell("hips", [-0.6, 1.34, 0], [0.4, 0.3, 0.38], "@body", k=0.2, hair=0.06),
        ell("loin", [-0.08, 1.56, 0], [0.58, 0.36, 0.42], "@body", k=0.22, hair=0.06),
        ell("chest", [0.52, 1.7, 0], [0.52, 0.48, 0.48], "@front", k=0.22, hair=0.06),
        cone("backLine", [0.55, 1.96, 0], [-0.6, 1.42, 0], 0.36, 0.34, "@back", k=0.22, hair=0.06),
        ell("belly", [0.1, 1.36, 0], [0.55, 0.28, 0.4], "@belly", k=0.18, hair=0.06),
    ],
    "tail": {"start": [-1.06, 1.34], "phi": 235, "turn": 10, "len": 0.42, "r": [0.09, 0.04], "pow": 0.8, "n": 3, "sway": 10, "speed": 0.5,
             "pts": 10, "k": 0.05, "kc": 0.01, "lead": 0.12},
    "ftoes": {"n": 0}, "htoes": {"n": 0},
    "drop": ("whiskerPad", "neck", "throat"),
    "set": {"arm": {"color": "@front"}, "skull": {"color": "@head"}, "snout": {"color": "@muzzle"}, "bridge": {"color": "@head"},
            "lip": {"color": "@lip", "r": [0.07, 0.05, 0.07]}, "jaw": {"color": "@chin", "r": [0.2, 0.07, 0.09]}, "noseTip": {"color": "@nose"},
            "paw": {"r": [0.16, 0.12, 0.13]}},
}
cols = {"body": "#6a5440", "front": "#705a44", "back": "#5c4836", "belly": "#7e6a54", "head": "#6c5642", "cheek": "#6c5642", "muzzle": "#4e4034",
        "lip": "#3e322a", "chin": "#5e4a3a", "nose": "#2a201a", "pad": "#4e3e30", "leg": "#5a4634", "foot": "#3a2e24", "hand": "#3a2e24",
        "claw": "#3a3028", "clawTip": "#8a7c66", "nail": "#3e342a", "ear": "#5e4a38", "earIn": "#7a6450", "lid": "#2a1e16", "eye": "#0e0a06",
        "tail": "#5c4836", "tooth": "#e0d6c0", "mane": "#3e3024"}

def extra(J, R, eyes):
    S = []
    H, N = P["H"], P["N"]
    # a horse's long face: a flat bridge, deep jowl, soft muzzle; a short upright mane along the neck
    # the NECK: one thick tapering column from the shoulders to the head (the template's neck ell alone left a gap)
    S += [cone("neckCol", [0.7, 1.92, 0], [H[0] - 0.12, H[1] - 0.04, 0], 0.36, 0.17, "@body", k=0.12, bone="neck"),
          ell("throatCol", [1.22, 2.1, 0], [0.36, 0.16, 0.15], "@front", k=0.1, bone="neck", rot=[0, 0, 34])]
    S += [ell("jowl", [H[0] + 0.02, H[1] - 0.12, 0.07], [0.15, 0.13, 0.07], "@head", k=0.05, bone="head", mirror=True),
          ell("muzzleSoft", [N[0] - 0.04, N[1] - 0.02, 0], [0.1, 0.085, 0.085], "@muzzle", k=0.04, bone="head"),
          ell("nostril", [N[0] - 0.0, N[1] + 0.02, 0.045], [0.02, 0.025, 0.015], "@nose", k=0.005, bone="head", op="sub", mirror=True),
          cone("maneR", [0.92, 2.28, 0], [1.62, 2.8, 0], 0.07, 0.05, "@mane", k=0.05, bone="neck"),
          ell("faceDeep", [(H[0] + N[0]) / 2 - 0.02, (H[1] + N[1]) / 2 - 0.03, 0], [0.3, 0.1, 0.085], "@head", k=0.06, bone="head", rot=[0, 0, -34])]
    # the FORE HANDS: knuckle-walking -- a fist, the three big hooked claws curled in toward the wrist, held off the ground
    Pw = J["footFL"]
    for i, dz in enumerate((-0.06, 0.0, 0.06)):
        a = [Pw[0] + 0.16, 0.13, Pw[2] + dz]; L = 0.42 if i == 1 else 0.36; r = 0.05
        pts = [[a[0] - 0.04, a[1] - 0.02, a[2], r], a + [r], [a[0] + 0.06, a[1] + 0.06, a[2], r * 0.85], [a[0] + 0.05, a[1] + 0.06 + L * 0.5, a[2], r * 0.6],
               [a[0] - 0.02, a[1] + 0.06 + L * 0.75, a[2], r * 0.35], [a[0] - 0.08, a[1] + 0.06 + L * 0.7, a[2], 0.0]]
        S.append(horn(f"claw{i}", pts, "@claw", "footFL", up=[0, 0, 1], aspect=0.5, tip="@clawTip", tipAt=0.6))
    S += [ell("knuckle", [Pw[0] + 0.06, 0.08, Pw[2]], [0.14, 0.08, 0.12], "@hand", k=0.04, bone="footFL", mirror=True)]
    # the HIND FEET: three short toes with small hoof-claws
    Q = J["footHL"]
    for i, dz in enumerate((-0.05, 0.0, 0.05)):
        b = [Q[0] + 0.14, 0.04, Q[2] + dz]
        S.append(horn(f"hclaw{i}", [[b[0] - 0.05, b[1] + 0.02, b[2], 0.03], b + [0.03], [b[0] + 0.05, b[1] - 0.01, b[2], 0.02], [b[0] + 0.07, 0.0, b[2], 0.0]],
                      "@nail", "footHL", up=[0, 0, 1], aspect=0.6))
    return S

coats = [{"name": "brown"}, {"name": "brown"},
         {"name": "grey-brown", "body": "#6a6052", "front": "#6e6456", "back": "#5e5648", "belly": "#7a7062", "head": "#6a6052", "tail": "#5e5648", "leg": "#5a5246"},
         {"name": "reddish", "body": "#7a5236", "front": "#7e583a", "back": "#6a462e", "belly": "#8a6446", "head": "#7a5638", "tail": "#6a462e", "leg": "#64462e"},
         {"name": "young", "scale": 0.35}]
about = ("CHALICOTHERIUM (Anisodon grande; 2026-12-21, code/tools/creaturegen/rework/icemam/chalicotherium.py, on ilib.py's quadruped template): "
         "EXTINCT -- a clawed perissodactyl (kin of horses and rhinos) of Miocene Europe and Asia, ~15 to ~5 million years ago; ~1.8-2 m "
         "at the shoulder. A HORSE-LIKE head (long face, deep jowl, upright ears, a short mane) on a fairly long neck; LONG forelimbs "
         "and SHORT hind legs, the back sloping steeply down from high withers to low hips as a gorilla's; the hands KNUCKLE-WALKING "
         "with three big hooked claws curled in off the ground (`horn`s); three-toed hind feet with small claws; a short tail; short "
         "brown hair. Coats: brown, grey-brown, reddish; young. Region: none (extinct; Europe and Asia).")
J, R, S = build_quad(NAME, P, cols, extra, about, coats=coats, shade={"back": 0.9, "belly": 1.08, "on": "@body"},
                     mesh={"tris": [9000, 2600], "focus": {"head": 4, "footFL": 3, "footHL": 2}},
                     extra={"gaits": {"walk": {"stride": 0.5, "lift": 0.12, "bob": 0.02}}})
check(NAME)
if "--shot" in sys.argv: render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
