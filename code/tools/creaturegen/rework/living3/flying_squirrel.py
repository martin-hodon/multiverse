# THE SIBERIAN FLYING SQUIRREL (Pteromys volans; 2026-12-21, rework/living3/flying_squirrel.py), on small/slib.py's
# quadruped template; its PATAGIUM the sugar glider's furred `membrane` (mammalsB/sugar_glider.py patagium(), copied here
# as `patagium()` with its sizes as arguments, and spread wider). What makes it a flying squirrel and not a glider possum
# or a red squirrel: a SQUIRREL's head -- round, blunt, short-muzzled, with rodent incisors and small round ears (no
# tufts) -- but with HUGE dark eyes (nocturnal) in a dark ring; the furred PATAGIUM from wrist to ankle a side, its free
# edge dark-rimmed, slung out between the legs even at rest (a furred cape along the flanks); a FLAT, FEATHER-SHAPED
# TAIL, the hairs combed out to both sides (two-ranked), half the body's length again; soft silver-grey fur above, white
# beneath. 15 cm head-body, 11 cm tail. Coats: Siberian (silver-grey), summer (browner), the southern flying squirrel
# (Glaucomys volans: smaller, grey-brown, the tail flat and darker).
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from l3lib import build_quad, check, face
from slib import ell, paint, add, lerp, bushy_tail, tail_pts

P = {
    "rear": [-0.028, 0.044, 0.042, 0.026, 0.029], "front": [0.032, 0.043, 0.032, 0.023, 0.025],
    "hind": [-0.04, 0.032, 0.034, 0.011], "fore": [0.04, 0.032, 0.031, 0.0105],
    "radii": [0.008, 0.0042, 0.0028], "foot": [0.0072, 0.0023, 0.0042], "hfoot": 1.7, "fpaw": 0.9,
    "H": [0.077, 0.056], "N": [0.1, 0.0495], "nr": 0.0026,
    "headForm": "rodent",
    "skull": [0.0195, 0.017, 0.0182], "snout": [0.0098, 0.0054], "cheek": [0.0125, 0.0105, 0.0105], "ckc": [0.004, -0.006, 0.0095],
    "snA": [0.005, -0.002], "skc": [-0.003, 0.001],
    "eye": [0.0868, 0.0598, 0.0118, 0.0064], "sink": 0.5, "socket": 1.1,
    "ear": {"rig": [0.068, 0.07, 0.012, 0.065, 0.081, 0.016, 0.005, 0.002], "L": 0.0105, "W": 0.0078, "thick": 0.0006,
            "up": [-0.3, 0.88, 0.38], "off": [-0.001, -0.002, -0.002], "face": [0.88, 0.05, 0.47], "cup": 0.6, "tipness": 0.8},
    "whisk": {"len": [0.024, 0.034], "rows": 4, "per": 3, "r": 0.0002},
    "tl": 0.0026, "tw": 0.0024,
    "hair": 0.6, "kb": 0.6,
    "tail": {"phi": 182, "turn": -6, "len": 0.11, "r": [0.004, 0.003], "pts": 14, "end": "", "up": 0.15, "sway": 12, "speed": 0.7},
    "ftoes": {"n": 4, "claw": "@claw", "clawL": 0.0028, "L": 0.005}, "htoes": {"n": 5, "claw": "@claw", "clawL": 0.003, "L": 0.0055},
    "trunk": [
        ell("rump", [-0.028, 0.044, 0], [0.042, 0.026, 0.029], "@body", k=0.012, pat="agouti"),
        ell("loin", [0.003, 0.046, 0], [0.034, 0.025, 0.028], "@body", k=0.012, pat="agouti"),
        ell("chest", [0.032, 0.043, 0], [0.03, 0.023, 0.025], "@front", k=0.011),
        ell("belly", [0.0, 0.031, 0], [0.047, 0.012, 0.022], "@belly", k=0.007, kc=0.003),
    ],
    "drop": ("tail",),
    "set": {"neck": {"r": [0.02, 0.018, 0.02]}, "throat": {"r": [0.015, 0.0105, 0.014]}},
}
cols = {"body": "#9a9a98", "front": "#9c9c9a", "head": "#9a9a98", "cheek": "#c0bebc", "belly": "#f2eee6", "muzzle": "#a8a6a2", "pad": "#c8c2bc",
        "chin": "#f2eee6", "nose": "#c49a98", "tooth": "#e2b464", "ear": "#8a8682", "earIn": "#b8a8a4", "leg": "#9a9a98", "foot": "#c8bcb4",
        "hand": "#c8bcb4", "claw": "#3a3432", "lid": "#1a1412", "eye": "#040303", "whisker": "#1e1a18",
        "ring": "#4a4644", "tail": "#8e8c88", "tailD": "#6a6662", "skin": "#8a8580", "rim": "#5a5652"}

def patagium(J, flank_y=0.04, flank_z=0.022, neck=(0.052, 0.046), tailb=(-0.062, 0.044), wrist=(0.006, 0.013, 0.046),
             ankle=(-0.004, 0.013, 0.046), sag=0.1, nu=16, nv=5):
    """the gliding membrane's LEFT half: a SQUARISH sheet with the limbs at its corners -- its free edge runs from the neck
    (on the body) out to the WRIST, straight-ish and a little concave back to the ANKLE, then in to the tail's base; the
    inner rows lie along the flank (inside the trunk's skin). `sag` draws each edge segment in toward the body (concave);
    the rim darkened by per-vertex tone, the underside paler (`under`). Skinned to the body and the fore/hind lower legs."""
    W = add(J["footFL"], list(wrist)); A = add(J["footHL"], list(ankle))
    Nk = [neck[0], neck[1], flank_z * 0.8]; Tb = [tailb[0], tailb[1], flank_z * 0.8]
    corners = [Nk, W, A, Tb]
    seg = [math.dist(corners[k], corners[k + 1]) for k in range(3)]; tot = sum(seg)
    def edge(u):   # a point of the free edge at arc fraction u, each segment bowed IN toward the body axis
        d = u * tot
        for k in range(3):
            if d <= seg[k] or k == 2:
                t = min(1.0, d / seg[k]); p = lerp(corners[k], corners[k + 1], t)
                b = math.sin(math.pi * t) * sag * seg[k]
                p[2] -= b * 0.8; p[1] += b * 0.35
                return p, k, t
            d -= seg[k]
    pts, skin, tone = [], [], []
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu + 1):
            u = i / nu
            e, k, t = edge(u)
            fl = [e[0], flank_y, flank_z]
            p = lerp(fl, e, v)
            p[1] += 0.003 * math.sin(math.pi * v)
            pts.append([round(c, 5) for c in p])
            # the corners ride their limbs: the wrist's segment ends on the fore leg, the ankle's on the hind
            wf = (t if k == 0 else (1 - t) if k == 1 else 0.0); wh = (t if k == 1 else (1 - t) if k == 2 else 0.0)
            if wf >= wh: skin.append([0, 1, round(min(1.0, v ** 1.3 * wf), 3)])
            else: skin.append([0, 2, round(min(1.0, v ** 1.3 * wh), 3)])
            tone.append(round(1 - 0.75 * max(0.0, (v - 0.72) / 0.28) ** 1.1, 3))
    tris = []
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i; b = a + 1; c = a + nu + 1; d = c + 1
            tris += [a, b, c, b, d, c]
    return {"id": "patagium", "type": "membrane", "pts": pts, "tris": tris, "bones": ["body", "legFLl", "legHLl"], "skin": skin,
            "r": 0.0011, "color": "@skin", "under": 1.6, "tone": tone, "mirror": True}

def extra(J, R, eyes):
    T = R["tail"]
    # the FLAT tail: a tube flattened to a ribbon (wider than deep), its hairs combed out to both sides by the coat
    rad = lambda t: 0.004 + 0.0075 * math.sin(min(1.0, 0.1 + t * 1.0) * math.pi * 0.9) ** 0.7
    tail = bushy_tail(T, rad, "@tail", n=8, hair=1, coat=1.0)
    for s in tail: s["pts"] = [p[:4] + [0.24] for p in s["pts"]]
    S = list(tail)
    ex, ey, ez = eyes["at"]
    # the dark ring round each huge eye, a pale cheek beneath
    S += [paint("eyeRing", [ex - 0.0006, ey, ez - 0.0006], [0.0058, 0.0082, 0.0082], "@ring", 0.0012, bone="head", mirror=True),
          paint("cheekW", [ex + 0.001, ey - 0.0085, ez - 0.001], [0.011, 0.0035, 0.0065], "@chin", 0.0015, bone="head", mirror=True)]
    S.append(patagium(J))
    return S

coats = [{"name": "Siberian"}, {"name": "Siberian"},
         {"name": "summer", "body": "#8e8274", "front": "#908476", "head": "#8e8274", "leg": "#8e8274", "tail": "#86796a", "tailD": "#5e5246", "skin": "#8a7e70"},
         {"name": "southern flying squirrel", "scale": 0.68, "body": "#8a7462", "front": "#8c7664", "head": "#8a7462", "leg": "#8a7462",
          "tail": "#7a6656", "tailD": "#4a3a30", "skin": "#86705e", "cheek": "#b8a898"}]
about = ("THE SIBERIAN FLYING SQUIRREL (Pteromys volans; 2026-12-21, code/tools/creaturegen/rework/living3/flying_squirrel.py, small/slib.py's "
         "quadruped template + the sugar glider's furred `membrane`): 15 cm and an 11 cm tail; a squirrel's round blunt head with small "
         "round untufted ears and HUGE dark eyes in dark rings; the furred PATAGIUM from wrist to ankle a side, slung out between the "
         "legs like a cape along the flanks, its rim darker; a FLAT feather-shaped tail, the hair combed out to both sides; soft "
         "silver-grey above, white beneath. Nocturnal, gliding from tree to tree in the northern forests (Finland, Baltic, Siberia "
         "to Japan's Hokkaido). Coats: Siberian, summer, southern flying squirrel (Glaucomys volans, 0.68x)")
coat = {"gap": 0.0014, "len": 0.02, "r": 0.0005, "sides": 2, "lean": 0.85, "vary": 0.2, "skirt": -1.1, "drop": 0, "face": 0.95, "rise": 0,
        "base": "@tail", "tip": "@tailD", "dark": 0, "hold": 0.5}
build_quad("flying-squirrel", P, cols, extra, about, coats=coats, extra={"shy": 8}, scx={"coat": coat, "patScale": 0.08},
           mesh={"tris": [4800, 1400], "focus": {"head": 6, "footFL": 2, "footHL": 2}})
check("creatures/mammals/flying-squirrel")
if "--shot" in sys.argv: face("creatures/mammals/flying-squirrel", "flying-squirrel", 0.085, 0.055, 0.08, views="q,top", look=(1.6, 0.4, 1.0))
