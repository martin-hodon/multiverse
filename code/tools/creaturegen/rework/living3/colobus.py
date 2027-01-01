# THE GUEREZA (mantled black-and-white colobus, Colobus guereza; 2026-12-20, rework/living3/colobus.py): written whole on
# its own rig in its standing pose with mammalsA/aprim.py (imported, the proboscis monkey's builder) at a vervet's size,
# then scaled K. What makes it a guereza: a GLOSSY BLACK body and limbs; a bare dark-grey face framed in WHITE (a white
# brow band over the eyes, white cheeks and a white beard round the chin and throat); the long white MANTLE -- a U of
# silky white hair from the shoulders down both flanks over the rump, hanging below the belly line like a fringe (strands
# grown on the mantle shapes, ilib.wool's coat); a LONG black tail ending in a big bushy WHITE TUFT; slender, a small
# round head, short muzzle; NO THUMBS (colobus = "mutilated": the hands four hooked fingers). Arboreal leaf-eater.
# Coats: guereza (the mantle long, the tuft big), the Kilimanjaro race (caudatus: the mantle longer, the tail white for
# most of its length). Variant `infant`: all white (the newborn's coat), .35 the size.
import math, sys, os, json
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mammalsA"))
from aprim import *                                   # noqa: F401,F403
sys.path.insert(0, os.path.join(CG, "dozen")); import dlib
sys.path.insert(0, os.path.join(HERE, "..", "icemam")); import ilib
sys.path.insert(0, HERE); from l3lib import index, check, face, shot
from primlib import hanging_locks, lock, strands
import random

N = "colobus"
K = 1.3          # written at a vervet's size, then scaled K (a guereza ~0.6 m head and body, 9-13 kg)
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 30, "graze": 0.4, "shy": 6, "print": "paw",
    "rear": [-0.11, 0.36, 0, 0.11, 0.075, 0.07], "front": [0.075, 0.375, 0, 0.11, 0.075, 0.068],
    "neck": [0.16, 0.4, 0, 0.21, 0.43, 0, 0.042, 0.038],
    "head": [0.24, 0.45, 0, 0.042],
    "muzzle": [0.262, 0.432, 0, 0.29, 0.422, 0, 0.02, 0.016], "nose": [0.296, 0.426, 0, 0.008],
    "eyes": [0.276, 0.458, 0.011, 0.005],
    "legs": {"front": [0.11, 0.35, 0.056, 0.165], "hind": [-0.14, 0.34, 0.055, 0.16], "radii": [0.026, 0.019, 0.014],
             "foot": [0.028, 0.015, 0.015], "kneeF": -1, "kneeH": 1, "bend": [1.02, 1.07], "toe": 0.02},
    "tail": {"path": [[-0.2, 0.37], [-0.27, 0.39], [-0.33, 0.35], [-0.36, 0.26], [-0.37, 0.17], [-0.365, 0.1], [-0.355, 0.04]],
             "r1": 0.013, "r2": 0.01, "sway": 9, "speed": 0.45},
    "gaits": {"walk": {"offsets": DIAG}},
    # the MANTLE's own bones (one a side, hung from the spine down the flank): they sway the cape a little
    "extras": [{"id": "mantle", "parent": "body", "from": [-0.02, 0.43, 0.03], "to": [-0.02, 0.3, 0.085], "r1": 0.004, "r2": 0.003, "mirror": True,
                "anim": {"axis": "x", "deg": 5, "speed": 0.55, "phase": 0.0, "amp": 1}}],
}
F = frames(N, RIG)
S = []
B = "@body"
gl = {"hair": 0.6}
# ---- the trunk: slender, black; the MANTLE a U of white over the rump and down both flanks (its strands grown below)
S += [
  ell("chest", [0.06, 0.375, 0], [0.1, 0.075, 0.066], B, k=0.028, rot=[0, 0, 6], **gl),
  ell("shoulder", [0.1, 0.405, 0], [0.06, 0.04, 0.07], B, k=0.022, **gl),
  ell("back", [-0.01, 0.405, 0], [0.12, 0.04, 0.062], B, k=0.028, kc=0.018, **gl),
  ell("loin", [-0.05, 0.375, 0], [0.095, 0.06, 0.062], B, k=0.028, **gl),
  ell("belly", [-0.005, 0.33, 0], [0.11, 0.05, 0.062], B, k=0.03, kc=0.02),
  ell("rump", [-0.13, 0.37, 0], [0.066, 0.064, 0.066], B, k=0.028, rot=[0, 0, -10], **gl),
  # the mantle: white sheets along each flank from the shoulder to the rump, joined in a U over the rump
  ell("mantleF", [0.03, 0.385, 0.05], [0.1, 0.05, 0.035], "@mantle", kc=0.01, rot=[0, 0, -4], mirror=True, op="paint"),
  ell("mantleB", [-0.08, 0.39, 0.052], [0.09, 0.05, 0.035], "@mantle", kc=0.01, rot=[0, 0, 4], mirror=True, op="paint"),
  ell("mantleR", [-0.15, 0.38, 0.0], [0.04, 0.05, 0.068], "@mantle", k=0.02, kc=0.015, rot=[0, 0, -12], hair=1),
  ell("mantleRp", [-0.15, 0.38, 0.0], [0.05, 0.035, 0.07], "@mantle", kc=0.02, op="paint"),
]
# ---- the MANTLE as LOCKS (round 2: no sheet): a U of long silky white hair from HIGH on the shoulders down both back
#      sides and round over the rump, three overlapping rows of tapered locks, each its own length, hanging well below
#      the belly; they ride the mantle bones (a gentle sway)
rng = random.Random(7)
def env(x):   # the lock length along the flank: short at the shoulder's front, longest over the rear flank, shorter round the rump
    if x > 0.06: return 0.11 + 0.09 * (0.13 - x) / 0.07
    return 0.2 + 0.04 * min(1.0, (0.06 - x) / 0.14)
for row, (dy, dz, clear, n, rr) in enumerate(((0.0, 0.0, 0.05, 22, 1.0), (-0.012, 0.01, 0.044, 20, 0.9), (-0.026, 0.018, 0.038, 18, 0.78), (-0.04, 0.026, 0.032, 15, 0.62))):
    R = []
    for i in range(n):   # along the flank: x 0.135 .. -0.13, the roots high on the back's side, unevenly spaced
        x = 0.135 - (0.265 * (i + 0.5 * (row % 2)) / n) + (rng.random() - 0.5) * 0.014
        top = (0.428 if x > -0.1 else 0.428 - (x + 0.1) * -0.2) + (rng.random() - 0.5) * 0.012
        R.append(([x, top + dy, 0.034 + dz], [0.0, 0.0, 1.0], env(x) * rr, clear))
    for i in range(7):   # round the rump: the U closing behind
        a = math.radians(80 - 64 * (i + 0.5 * (row % 2)) / 7)
        o = [-math.cos(a), 0.0, math.sin(a)]
        c = [-0.13 + o[0] * (0.045 + dz), 0.42 + dy - 0.01 * (1 - math.sin(a)), o[2] * (0.045 + dz)]
        R.append((c, o, (0.2 - 0.05 * (1 - math.sin(a))) * rr, clear * 0.85))
    S += strands(hanging_locks(f"mtl{row}_", R, rng, "@mantle", bone="mantleL", r0=0.0068 - 0.0008 * row, back=0.022, vary=0.3),
                 n=8, sides=4, far_every=3, skin=0.4)   # (strands: the triangle budget)
# ---- the head: small and round, black crown; the bare grey face framed in white (brow band, cheeks, beard)
S += [
  ell("neck", [0.19, 0.41, 0], [0.046, 0.044, 0.04], B, k=0.022, bone="neck", **gl),
  ell("cranium", [0.238, 0.46, 0], [0.04, 0.038, 0.037], B, k=0.018, bone="head", **gl),
  ell("browBand", [0.262, 0.478, 0], [0.018, 0.009, 0.034], "@white", k=0.008, kc=0.005, rot=[0, 0, -15], bone="head", hair=0.8),
  ell("cheekW", [0.258, 0.442, 0.026], [0.012, 0.028, 0.01], "@white", k=0.008, kc=0.006, rot=[0, -40, -8], mirror=True, bone="head", hair=0.9),
  ell("ringW", [0.262, 0.45, 0.0], [0.022, 0.04, 0.04], "@white", kc=0.008, op="paint", bone="head"),
  ell("beard", [0.262, 0.41, 0], [0.022, 0.02, 0.026], "@white", k=0.01, kc=0.008, rot=[0, 0, 15], bone="head", hair=0.9),
  ell("throatW", [0.225, 0.405, 0], [0.026, 0.024, 0.032], "@white", k=0.012, kc=0.01, bone="neck", hair=0.9),
  ell("face", [0.272, 0.45, 0], [0.024, 0.028, 0.024], "@face", k=0.01, kc=0.005, bone="head"),
  ell("faceP", [0.285, 0.447, 0], [0.012, 0.03, 0.022], "@face", kc=0.004, op="paint", bone="head"),
  ell("muzzle", [0.283, 0.432, 0], [0.02, 0.016, 0.018], "@face", k=0.008, kc=0.005, bone="head"),
  ell("noseP", [0.298, 0.437, 0], [0.006, 0.006, 0.01], "@nose", k=0.003, kc=0.002, bone="head"),
  ell("nostril", [0.302, 0.433, 0.003], [0.002, 0.0015, 0.002], "@nostril", k=0.001, kc=0.001, mirror=True, bone="head"),
  ell("lip", [0.296, 0.421, 0], [0.01, 0.005, 0.012], "@face", k=0.004, kc=0.003, bone="head"),
  ell("mouth", [0.302, 0.424, 0], [0.007, 0.0014, 0.009], "@nostril", kc=0.001, op="paint", bone="head"),
  ell("jaw", [0.279, 0.418, 0], [0.021, 0.011, 0.017], "@face", k=0.007, kc=0.004, bone="head"),
  ear("ear", [0.232, 0.462, 0.035], [-0.2, 0.3, 1], [-0.25, 1, 0], 0.013, 0.01, B, "@earIn", cup=0.45, tip=0.7),
]
# ---- the limbs (aprim's monkey limbs, slimmer), black; NO THUMB on the hands
S += [s for s in monkey_limbs(F, 0.57, H=B, HAND="@hand", fur={"hair": 0.6}, thick=1.0, fingers=1.25) if s["id"] != "thumb"]
# ---- the tail: long, black, the end half a big bushy white TUFT
P = RIG["tail"]["path"]
S += [cone("tailRoot", [-0.18, 0.37, 0], [P[0][0] + 0.005, P[0][1], 0], 0.018, 0.013, B, k=0.007, kc=0.004, bone="tail")]
def trad(g):
    t = max(0.0, (g - 0.45) / 0.55)
    return 0.011 - 0.004 * g + 0.017 * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.7 * (1 - 0.6 * t ** 4)
S += [sweep_tail(P, trad, "@body", n=36, hair=1, bands=[[0.0, 0.42, "@body"], [0.5, 1.0, "@tuft"]], bandEdge=0.03, end="round")]
# the PLUME (round 2): many long white locks along the tail's end half, splayed round it, widest in the middle
mt = len(P) - 2
def tp(g): q = bspline(P, g); return [q[0], q[1], 0.0]
for i in range(60):
    g = 0.44 + 0.46 * i / 59 + (rng.random() - 0.5) * 0.02
    a, b = tp(g), tp(min(1.0, g + 0.02)); d = nrm(sub(b, a))
    e1 = nrm([d[1], -d[0], 0.0]); th = 2.399 * i
    rad = [math.cos(th) * e1[0], math.cos(th) * e1[1], math.sin(th)]
    Lk = 0.09 + 0.05 * rng.random()
    g2 = min(1.0, g + Lk / 0.33)
    spread = 0.016 + 0.03 * math.sin(math.pi * min(1.0, (g - 0.42) / 0.5)) ** 0.8
    m1, e2 = tp(min(1.0, (g + g2) / 2)), tp(g2)
    q1 = tp(min(1.0, g + 0.04))
    path = [a, [q1[0] + rad[0] * spread * 0.75, q1[1] + rad[1] * spread * 0.75, rad[2] * spread * 0.75], [m1[0] + rad[0] * spread, m1[1] + rad[1] * spread, rad[2] * spread],
            [e2[0] + rad[0] * spread * 0.9, max(0.012, e2[1] + rad[1] * spread * 0.9 - (Lk * 0.25 if g2 >= 1 else 0)), rad[2] * spread * 0.9]]
    bi = min(mt - 1, int(g * mt))
    S.append(lock(f"plume{i}", path, 0.0058, color="@tuft", aspect=1.0, bone="tail" if bi == 0 else f"tail{bi}", mirror=False))
strands([s for s in S if s["id"].startswith("plume")], n=5, sides=4, far_every=3, skin=0.4)   # (strands: the triangle budget)

cols = {"body": "#141210", "mantle": "#f2f0ea", "white": "#f0eee8", "tuft": "#f0eee6", "face": "#5a5450", "nose": "#3a3432",
        "nostril": "#120e0c", "earIn": "#3a3230", "hand": "#1e1a18", "eye": "#4a2a14", "lid": "#3a3230", "leg": "#141210", "foot": "#1e1a18"}
eyes = {"at": [0.281, 0.459, 0.0115], "from": [0.25, 0.459, 0.007], "r": 0.005, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.7, "socket": 1.2}
about = ("THE GUEREZA (mantled black-and-white colobus, Colobus guereza; 2026-12-20, code/tools/creaturegen/rework/living3/colobus.py, written "
         "whole on its own rig in its standing pose with mammalsA/aprim.py at a vervet's size, then scaled 1.3): ~0.6 m head and body, "
         "the tail ~0.75 m. A GLOSSY BLACK slender monkey; the bare dark-grey face framed in WHITE (a white brow band, white cheeks and "
         "beard); the long white MANTLE -- a U of silky hair from the shoulders down both flanks and over the rump, hanging below the "
         "belly as a fringe (wool strands); a long black tail ending in a big bushy WHITE TUFT; NO THUMBS (four hooked fingers). An "
         "arboreal leaf-eater of the East and Central African forests (Ethiopia's highlands, Kenya, Uganda). Coats: guereza, Kilimanjaro "
         "(the mantle longer, the tail whiter). Variant `infant`: all white, .35 the size.")
coats = [{"name": "guereza"}, {"name": "guereza"}, {"name": "Kilimanjaro", "body": "#101010"}]
variants = {"infant": {"scale": 0.35, "colors": {"body": "#ece8e2", "face": "#d8b8a8", "hand": "#c8a89a", "foot": "#c8a89a", "leg": "#ece8e2"}}}
build(N, RIG, about, cols, S, eyes=eyes, extra={"coats": coats, "variants": variants},
      mesh={"cell": 0.0036, "tris": [8000, 2400], "focus": {"head": 6, "footFL": 3, "footFR": 3, "footHL": 3, "footHR": 3}})

d = read(MAM + N + ".json")
dlib.scale_def(d, K)
d["tail"]["path"] = [[round(x * K, 4), round(y * K, 4)] for x, y in d["tail"]["path"]]
d["sculpt"]["mesh"]["cell"] = round(0.0036 * K, 4)
open(MAM + N + ".json", "w").write(dumps(d))
index("creatures/mammals/" + N, "creatures/mammals/")
check("creatures/mammals/" + N)
if "--shot" in sys.argv:
    face("creatures/mammals/" + N, N, 0.37, 0.58, 0.28, views="side,q", look=(0.6, 0.25, 1.8))
