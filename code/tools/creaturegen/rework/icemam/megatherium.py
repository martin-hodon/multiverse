# MEGATHERIUM (Megatherium americanum, the giant ground sloth; 2026-12-20, rework/icemam/megatherium.py, ilib.py's quadruped
# template): EXTINCT -- the Pleistocene of South America (the pampas of Argentina, Bolivia, Uruguay), ~2 million to ~12,000
# years ago; a relative of today's tree sloths the size of an elephant -- ~6 m from nose to tail tip, ~4 t. On all fours
# ~1.8 m high at the hips; it could REAR UP on its hind legs and tail (a tripod) to ~3.5 m to pull down branches. Its
# build: an enormously heavy PELVIS and hindquarters, the body widest and highest at the hips and narrowing to the
# shoulders; short, massive hind legs, the hind feet turned so it walked on their OUTER EDGES; long powerful forelimbs
# ending in hands with THREE HUGE CURVED CLAWS (to ~30 cm) that it could not walk on flat -- it walked on its knuckles,
# the claws folded in under; a long, very THICK, muscular TAIL; a rather small, narrow, long head with a deep lower jaw
# and a prehensile upper lip, small eyes and ears; a coat of coarse shaggy brown hair.
# Written whole on ilib.py's quadruped template (the rig from these numbers, the sculpt laid on its joints): the trunk as
# four masses (hips, loin, chest, a deep belly), the fore hands with three big `horn` claws folded in under the knuckles,
# the hind feet on their outer edges with small claws, the tail ONE sweep, the coat `shag` and ilib.wool's short strands.
# (The engine has no rearing pose for a rig like this: it stands and walks on all fours.) Coats: brown, grey-brown, rufous;
# young.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
from ilib import *

P = {
    "rear": [-0.85, 1.72, 0.95, 0.72, 0.8], "front": [0.8, 1.72, 0.62, 0.5, 0.44],
    "hind": [-0.95, 1.5, 0.56, 0.72], "fore": [1.0, 1.72, 0.42, 0.98],
    "radii": [0.3, 0.22, 0.19], "foot": [0.28, 0.1, 0.2], "hfoot": 1.25, "hfootW": 1.0, "fpaw": 1.0,
    "neck": [1.25, 1.86, 0, 1.75, 1.9, 0, 0.3, 0.22],
    "H": [1.95, 1.9], "N": [2.55, 1.68], "nr": 0.06,
    "skull": [0.27, 0.2, 0.18], "snout": [0.13, 0.085], "cheek": [0.18, 0.17, 0.12], "ckc": [0.1, -0.12, 0.07],
    "snA": [0.08, -0.05], "skc": [-0.02, 0.03],
    "eye": [2.13, 1.98, 0.15, 0.024], "sink": 0.55, "socket": 1.15,
    "ear": {"rig": [1.86, 2.06, 0.14, 1.84, 2.14, 0.2, 0.04, 0.02], "L": 0.07, "W": 0.05, "up": [-0.3, 0.8, 0.6],
            "face": [0.7, 0.1, 0.7], "thick": 0.006, "cup": 0.6, "tipness": 0.4, "off": [0.0, -0.015, -0.01], "rootHalf": 0.85},
    "tl": 0, "headForm": "rodent", "headTurn": 16, "shy": 2,
    "hair": 0.18, "kb": 0.5, "fleg": 1.15, "thigh": 1.2, "neckZ": 1.1,
    "trunk": [
        ell("hips", [-0.95, 1.76, 0], [0.95, 0.74, 0.95], "@body", k=0.25, hair=0.18, pat="shag"),
        ell("loin", [-0.15, 1.72, 0], [0.75, 0.6, 0.72], "@body", k=0.25, hair=0.18, pat="shag"),
        ell("chest", [0.75, 1.75, 0], [0.6, 0.48, 0.44], "@front", k=0.22, hair=0.18, pat="shag"),
        ell("belly", [-0.4, 1.38, 0], [0.95, 0.34, 0.76], "@belly", k=0.2, kc=0.08, hair=0.18, pat="shag"),
        ell("rumpTop", [-1.15, 2.12, 0], [0.62, 0.42, 0.7], "@back", k=0.2, hair=0.18, pat="shag"),
    ],
    "tail": {"start": [-1.8, 1.5], "phi": 240, "turn": -34, "len": 2.05, "r": [0.46, 0.13], "pow": 0.8, "n": 5, "sway": 6, "speed": 0.3,
             "pts": 18, "k": 0.2, "kc": 0.02, "lead": 0.35, "x": {"pat": "shag", "hair": 0.18}},
    "ftoes": {"n": 0}, "htoes": {"n": 0},
    "drop": ("whiskerPad",),
    "set": {"arm": {"pat": "shag", "hair": 0.18, "color": "@front"}, "forearm": {"pat": "shag", "hair": 0.15, "color": "@leg"},
            "thigh": {"pat": "shag", "hair": 0.18}, "shin": {"pat": "shag", "hair": 0.15},
            "neck": {"pat": "shag", "hair": 0.16, "color": "@front"}, "throat": {"color": "@front", "pat": "shag"},
            "skull": {"color": "@head"}, "snout": {"color": "@muzzle"}, "bridge": {"color": "@head"},
            "lip": {"color": "@lip", "r": [0.08, 0.06, 0.07]}, "jaw": {"color": "@chin", "r": [0.2, 0.09, 0.11]}, "noseTip": {"color": "@nose"},
            "paw": {"r": [0.22, 0.12, 0.17]}},
}
cols = {"body": "#6a4e34", "front": "#6e5238", "back": "#5e4430", "belly": "#7a5e44", "head": "#6a5038", "cheek": "#6a5038", "muzzle": "#4e3e30",
        "lip": "#3e3028", "chin": "#5e4634", "nose": "#2a201a", "pad": "#5e4836", "leg": "#5a422e", "foot": "#3a2c22", "hand": "#3a2c22",
        "claw": "#8a7a62", "nail": "#3e342a", "ear": "#5e4634", "earIn": "#7a6450", "lid": "#2a1e16", "eye": "#0e0a06", "tail": "#5e4430",
        "tooth": "#e0d6c0", "woolTip": "#8a6a48"}

def extra(J, R, eyes):
    S = []
    H, N = P["H"], P["N"]
    # the PREHENSILE upper lip drawn down over the lower; the deep lower jaw
    S += [ell("upLip", [N[0] - 0.05, N[1] - 0.05, 0], [0.075, 0.065, 0.075], "@lip", k=0.04, bone="head", rot=[0, 0, -25]),
          ell("deepJaw", [H[0] + 0.2, H[1] - 0.2, 0.06], [0.2, 0.12, 0.06], "@chin", k=0.06, bone="head", rot=[0, 0, -12], mirror=True),
          ell("nostril", [N[0] + 0.035, N[1] + 0.0, 0.03], [0.012, 0.016, 0.012], "@nose", k=0.005, bone="head", op="sub", mirror=True)]
    # the FORE HANDS: knuckle-walkers -- the hand a broad fist on its outer side, three huge curved CLAWS (the middle
    # one the biggest, ~33 cm) arching forward out of the fist, then down, back and INWARD, the tips held off the ground
    Pw = J["footFL"]
    for i, (dz, L, r) in enumerate(((-0.1, 1.15, 0.07), (0.0, 1.35, 0.08), (0.1, 1.15, 0.07))):
        a = [Pw[0] + 0.12, 0.36, Pw[2] + dz]
        q = lambda u, v, w: [a[0] + u * L, a[1] + v * L, a[2] + dz * 0.2 - w * L]
        pts = [q(-0.08, 0.02, 0) + [r], a + [r], q(0.12, 0.05, 0.0) + [r * 0.9], q(0.24, -0.02, 0.02) + [r * 0.75],
               q(0.28, -0.14, 0.04) + [r * 0.55], q(0.22, -0.24, 0.06) + [r * 0.33], q(0.12, -0.26, 0.08) + [0.0]]
        S.append(horn(f"claw{i}", pts, "@claw", "footFL", up=[0, 0, 1], aspect=0.5))
    S += [ell("knuckle", [Pw[0] + 0.06, 0.2, Pw[2] + 0.04], [0.16, 0.14, 0.14], "@hand", k=0.06, bone="footFL", mirror=True)]
    # the HIND FEET on their outer edges: small claws along the outer side
    Q = J["footHL"]
    for i, dx in enumerate((0.1, 0.22)):
        b = [Q[0] + dx, 0.08, Q[2] + 0.16]
        S.append(horn(f"hclaw{i}", [[b[0] - 0.04, b[1] + 0.02, b[2] - 0.04, 0.035], b + [0.035], [b[0] + 0.07, b[1] - 0.03, b[2] + 0.01, 0.022], [b[0] + 0.1, 0.02, b[2] + 0.01, 0.0]],
                      "@nail", "footHL", up=[0, 0, 1], aspect=0.6))
    return S

coats = [{"name": "brown"}, {"name": "brown"},
         {"name": "grey-brown", "body": "#6a5e4e", "front": "#6e6252", "back": "#5e5444", "belly": "#7a6e5c", "head": "#6a5e4e", "tail": "#5e5444", "leg": "#5a5042"},
         {"name": "rufous", "body": "#7a4e2e", "front": "#7e5434", "back": "#6a4228", "belly": "#8a6040", "head": "#7a5234", "tail": "#6a4228", "leg": "#64422a"},
         {"name": "young", "scale": 0.35}]
about = ("MEGATHERIUM americanum, the giant ground sloth (2026-12-20, code/tools/creaturegen/rework/icemam/megatherium.py, on ilib.py's quadruped "
         "template): EXTINCT -- the Pleistocene pampas of South America, ~2 million to ~12,000 years ago; ~6 m nose to tail, ~4 t, ~1.8 m at "
         "the hips on all fours. The body widest and highest at the HIPS (a huge pelvis), narrowing to the shoulders; short massive hind "
         "legs on the feet's outer edges; long powerful forelimbs, the hands knuckle-walking with THREE HUGE CURVED CLAWS folded in under "
         "(`horn`s, the middle ~32 cm); a long very THICK tail (one sweep); a small long narrow head, a deep lower jaw and a prehensile "
         "upper lip, small eyes and ears; coarse shaggy brown hair (`shag` + ilib.wool strands). It could rear up on its hind legs and tail "
         "-- the engine has no such pose for this rig, so it stands and walks on all fours. Coats: brown, grey-brown, rufous; young. "
         "Region: none (extinct; South America).")
J, R, S = build_quad("megatherium", P, cols, extra, about, coats=coats, shade={"back": 0.9, "belly": 1.08, "on": "@body"},
                     mesh={"tris": [10000, 2800], "focus": {"head": 4, "footFL": 3, "footHL": 2}},
                     extra={"gaits": {"walk": {"stride": 0.5, "lift": 0.12, "bob": 0.02}}},
                     scx={"coat": wool(0.13, 0.04, 0.008, "@body", "@woolTip", lean=0.96, drop=0.75, skirt=-0.5, face=0.3, rise=0.0, vary=0.35, dark=0.3, sparse=0.3)})
# (the strands on the trunk, neck and upper legs: mark the shapes and save again)
import json
f = os.path.join(CG, "..", "..", "assets", "creatures", "mammals", "megatherium.json")
d = read(f)
mark_coat(d, {"hips": 0.9, "loin": 0.9, "chest": 1.0, "belly": 1.2, "rumpTop": 0.7, "neck": 1.0, "throat": 1.2, "arm": 0.9, "thigh": 0.8})
dlib.save("mammals/megatherium", d)
check("megatherium")
if "--shot" in sys.argv: render("megatherium", sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
