# THE SUGAR GLIDER (2026-12-19, rework/mammalsB/sugar_glider.py, slib.py's quadruped template + a membrane): a tiny
# gliding possum of eastern Australia and New Guinea -- 17 cm of soft grey fur and a tail as long again; a short round
# head with HUGE dark bulging eyes (it is nocturnal), thin upright rounded ears that are near bare, a short pink-nosed
# muzzle; a DARK STRIPE from between the eyes down the middle of the back, dark bars from each eye back to the ear;
# cream beneath; the PATAGIUM, a furred gliding membrane from the wrist to the ankle on each side -- grey above, pale
# beneath -- slung between its splayed legs; a long FLUFFY tail (17 cm), its hairs dark-tipped.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *

P = {
    "rear": [-0.03, 0.047, 0.045, 0.028, 0.031], "front": [0.035, 0.046, 0.034, 0.025, 0.027],
    "hind": [-0.04, 0.034, 0.03, 0.012], "fore": [0.042, 0.034, 0.027, 0.011],
    "radii": [0.0085, 0.0045, 0.003], "foot": [0.0075, 0.0024, 0.0045], "hfoot": 1.6, "fpaw": 0.9,
    "H": [0.083, 0.058], "N": [0.109, 0.052], "nr": 0.0028,
    "headForm": "rodent",
    "skull": [0.02, 0.0175, 0.019], "snout": [0.0105, 0.0055], "cheek": [0.013, 0.011, 0.011], "ckc": [0.004, -0.006, 0.01],
    "snA": [0.006, -0.002], "skc": [-0.003, 0.001],
    "eye": [0.094, 0.0625, 0.0118, 0.0062], "sink": 0.42, "socket": 1.06,
    "ear": {"rig": [0.074, 0.072, 0.012, 0.07, 0.088, 0.019, 0.006, 0.002], "L": 0.0155, "W": 0.0085, "thick": 0.0006,
            "up": [-0.25, 0.85, 0.45], "off": [-0.001, -0.002, -0.002], "face": [0.88, 0.05, 0.47], "cup": 0.6, "tipness": 0.75},
    "whisk": {"len": [0.022, 0.03], "rows": 3, "per": 3, "r": 0.0002},
    "tl": 0.0, "tw": 0.002,
    "hair": 0.5, "kb": 0.6,
    "tail": {"phi": 182, "turn": -10, "len": 0.17, "r": [0.005, 0.004], "pts": 14, "end": "", "up": 0.2, "sway": 14, "speed": 0.7},
    "ftoes": {"n": 5, "claw": "@claw", "clawL": 0.003, "L": 0.0055}, "htoes": {"n": 5, "claw": "@claw", "clawL": 0.003, "L": 0.006},
    "trunk": [
        ell("rump", [-0.03, 0.047, 0], [0.045, 0.028, 0.031], "@body", k=0.012),
        ell("loin", [0.003, 0.049, 0], [0.036, 0.027, 0.03], "@body", k=0.012),
        ell("chest", [0.035, 0.046, 0], [0.032, 0.025, 0.027], "@front", k=0.011),
        ell("belly", [0.0, 0.033, 0], [0.05, 0.013, 0.024], "@belly", k=0.007, kc=0.003),
    ],
    "drop": ("tail",),
    "set": {"neck": {"r": [0.021, 0.019, 0.021]}, "throat": {"r": [0.016, 0.011, 0.015]}, "noseTip": {"r": [0.0024, 0.0022, 0.003]}},
}
cols = {"body": "#8a8a8e", "front": "#8c8c90", "head": "#8a8a8e", "cheek": "#a8a6a8", "belly": "#e8e0d0", "muzzle": "#9a9898", "pad": "#c8c0c0",
        "chin": "#ece4d6", "nose": "#d8a0a8", "tooth": "#e8dcc0", "ear": "#5a5458", "earIn": "#c8a8b0", "leg": "#8a8a8e", "foot": "#d0b8b8",
        "hand": "#d0b8b8", "claw": "#3a3434", "lid": "#1a1210", "eye": "#040303", "whisker": "#1e1a18",
        "stripe": "#2a2626", "tail": "#7a7a7e", "tailD": "#2e2c2c", "tailTip": "#141212", "skin": "#86868a"}

def patagium(J):
    """the gliding membrane's LEFT half: a grid from the flank (inner rows, on the body) out to the free edge from the
    wrist to the ankle, the edge drawn in toward the flank between them (a sheet slung between the legs)"""
    W = add(J["footFL"], [0.003, 0.016, 0.01]); A = add(J["footHL"], [-0.002, 0.018, 0.012])
    nu, nv = 9, 4
    pts, skin, tone = [], [], []
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            u = i / nu
            x = W[0] + (A[0] - W[0]) * u
            flank = [x, 0.044 - 0.004 * math.sin(math.pi * u), 0.024 + 0.003 * math.sin(math.pi * u)]   # (inside the trunk's skin)
            edge = lerp(W, A, u)
            # (2026-12-19 motion review: folded closer -- drawn up 1.4 cm and bowed out only 1.2 cm; out 3 cm it stood off
            #  the flanks as two flat flaps while it walked)
            edge = add(edge, [0, 0.014 * math.sin(math.pi * u), 0.004 * math.sin(math.pi * u) ** 0.6])  # (drawn up, and bowed out a little: a furred fold)
            edge[2] = flank[2] + 0.5 * (edge[2] - flank[2]) * math.sin(math.pi * u) + (edge[2] - flank[2]) * (1 - math.sin(math.pi * u))   # (between the limbs drawn in to the flank)
            p = lerp(flank, edge, v)
            p[1] += 0.004 * math.sin(math.pi * v) * (0.6 + 0.4 * math.sin(math.pi * u))                 # (arched up a little)
            pts.append([round(c, 5) for c in p])
            limb = 1 if u < 0.5 else 2
            w = v ** 1.5 * (1 - math.sin(math.pi * u) * 0.85)
            skin.append([0, limb, round(min(1.0, w), 3)])
            tone.append(round(1 - 0.5 * max(0.0, (v - 0.6) / 0.4) ** 1.5, 3))   # (the dark-edged rim)
    tris = []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i; b = a + 1; c = a + nu + 1; d = c + 1
            tris += [a, b, c, b, d, c]   # (the +1 side looks up: the fur; the under side pale)
    return {"id": "patagium", "type": "membrane", "pts": pts, "tris": tris, "bones": ["body", "legFLl", "legHLl"], "skin": skin,
            "r": 0.0011, "color": "@skin", "under": 1.5, "tone": tone, "mirror": True}

def extra(J, R, eyes):
    T = R["tail"]
    rad = lambda t: 0.0035 + 0.0012 * min(1.0, t / 0.2)
    out = bushy_tail(T, rad, "@tail", n=8, hair=1, coat=1.0)
    # the DORSAL STRIPE from between the eyes over the crown and down the back to the rump
    out += [paint("stripeHead", [0.085, 0.077, 0], [0.026, 0.006, 0.0032], "@stripe", 0.0012, bone="head", rot=[0, 0, -10]),
            paint("stripeNeck", [0.058, 0.07, 0], [0.022, 0.012, 0.0034], "@stripe", 0.0012, bone="neck"),
            paint("stripeBack", [0.0, 0.074, 0], [0.075, 0.012, 0.0036], "@stripe", 0.0013)]
    # the dark bar from each eye back to the ear, the pale cheek under it
    ex, ey, ez = eyes["at"]
    out += [paint("eyeBar", [ex - 0.009, ey + 0.003, ez - 0.002], [0.012, 0.0028, 0.006], "@stripe", 0.0011, bone="head", rot=[0, 0, 15], mirror=True),
            paint("cheekW", [ex + 0.002, ey - 0.008, ez], [0.012, 0.004, 0.006], "@chin", 0.0015, bone="head", mirror=True)]
    out.append(patagium(J))
    return out
coats = [{"name": "grey"}, {"name": "grey"},
         {"name": "fawn", "body": "#a89480", "front": "#a89682", "head": "#a89480", "leg": "#a89480", "tail": "#988472", "skin": "#a49080", "stripe": "#5a4436"},
         {"name": "leucistic", "body": "#f0ece6", "front": "#f0ece6", "head": "#f0ece6", "leg": "#f0ece6", "tail": "#ece8e2", "tailD": "#e0dcd6",
          "tailTip": "#e8e4de", "skin": "#ece8e2", "stripe": "#ece8e2", "ear": "#e8d8d8", "cheek": "#f4f0ea"}]
about = ("a SUGAR GLIDER (2026-12-19, code/tools/creaturegen/rework/mammalsB/sugar_glider.py, slib.py's quadruped template): 17 cm, a tiny "
         "gliding possum; a short round head with huge dark bulging eyes, thin upright near-bare rounded ears, a short pink-nosed "
         "muzzle; a dark stripe from between the eyes down the back, dark bars from the eyes to the ears, cream beneath; the "
         "PATAGIUM a furred `membrane` a side from wrist to ankle, its edge bowed out between the legs and darkened (per-vertex `tone`), grey above and paler "
         "beneath, skinned to the body and the fore and hind lower legs; a long fluffy tail (17 cm), its hairs dark-tipped. "
         "Coats: grey, fawn, leucistic")
coat = {"gap": 0.0018, "len": 0.012, "r": 0.0005, "sides": 3, "lean": 0.75, "vary": 0.25, "skirt": -1.1, "drop": 0, "face": 0.95, "rise": 0,
        "base": "@tail", "tip": "@tailD", "dark": 0, "hold": 0.5}
build_quad("sugar-glider", P, cols, extra, about, coats=coats, extra={"shy": 8}, scx={"coat": coat},
           mesh={"tris": [4800, 1400], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
check("sugar-glider")
if "--shot" in sys.argv: render("sugar-glider")
