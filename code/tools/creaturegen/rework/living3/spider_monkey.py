# GEOFFROY'S SPIDER MONKEY (Ateles geoffroyi; 2026-12-21, rework/living3/spider_monkey.py): written whole on its own rig
# in its standing pose with mammalsA/aprim.py (imported) at a vervet's size, then scaled K. What makes it a spider
# monkey: VERY LONG THIN LIMBS (the arms longer than the legs: the shoulders stand higher than the hips), a slim
# pot-bellied trunk, a SMALL round head on a short neck with a short muzzle, a bare dark face with pale skin rings round
# the eyes and muzzle; a VERY LONG PREHENSILE TAIL (longer than head and body) held up and arched over the back, its end
# curled, the last third bare beneath (a grip pad); long hooked hands with NO THUMB. Buff to golden-brown, the arms,
# legs, hands and feet and the crown dark (black-handed); the belly and chin paler.
# Coats: golden (Yucatan), red-brown, dark (Panama, the black-browed).
import math, sys, os, json
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mammalsA"))
from aprim import *                                   # noqa: F401,F403
sys.path.insert(0, os.path.join(CG, "dozen")); import dlib
sys.path.insert(0, HERE); from l3lib import index, check, face, shot

N = "spider-monkey"
K = 1.15         # written at a vervet's size, then scaled K (~0.45 m head and body, the tail ~0.75 m, 6-9 kg)
TP = [[-0.17, 0.41], [-0.23, 0.47], [-0.27, 0.57], [-0.24, 0.66], [-0.16, 0.71], [-0.07, 0.71], [-0.02, 0.67], [-0.03, 0.63], [-0.07, 0.63]]
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 40, "graze": 0.3, "shy": 6, "print": "paw",
    "rear": [-0.1, 0.39, 0, 0.1, 0.075, 0.068], "front": [0.07, 0.505, 0, 0.1, 0.085, 0.072],
    "neck": [0.13, 0.535, 0, 0.175, 0.565, 0, 0.036, 0.034],
    "head": [0.2, 0.575, 0, 0.04],
    "muzzle": [0.226, 0.557, 0, 0.253, 0.548, 0, 0.019, 0.015], "nose": [0.259, 0.554, 0, 0.008],
    "eyes": [0.239, 0.584, 0.012, 0.0057],
    "legs": {"front": [0.1, 0.45, 0.055, 0.23], "hind": [-0.12, 0.33, 0.055, 0.165], "radii": [0.02, 0.015, 0.012],
             "foot": [0.03, 0.012, 0.012], "kneeF": -1, "kneeH": 1, "bend": [1.09, 1.16], "toe": 0.02},
    "tail": {"path": TP, "r1": 0.011, "r2": 0.006, "sway": 7, "speed": 0.4},
    "gaits": {"walk": {"offsets": DIAG}},
}
DY = -0.03   # (round 2: the whole trunk and head carried 3 cm lower on the shorter legs)
for k in ("rear", "front"): RIG[k][1] += DY
for k in ("neck", "muzzle"): RIG[k][1] += DY; RIG[k][4] += DY
for k in ("head", "nose", "eyes"): RIG[k][1] += DY
RIG["tail"]["path"] = [[x, y + DY] for x, y in RIG["tail"]["path"]]; TP = RIG["tail"]["path"]
F = frames(N, RIG)
S = []
B, D = "@body", "@limb"
ag = {"pat": "agouti", "hair": 0.6}
# ---- the trunk: slim and short, the shoulders high (the arms long), a POT BELLY, paler beneath
S += [
  ell("chest", [0.06, 0.49, 0], [0.095, 0.085, 0.07], B, k=0.026, rot=[0, 0, 28], **ag),
  ell("shoulder", [0.09, 0.525, 0], [0.055, 0.042, 0.068], B, k=0.022, **ag),
  ell("back", [-0.02, 0.475, 0], [0.11, 0.042, 0.058], B, k=0.026, kc=0.016, rot=[0, 0, 30], **ag),
  ell("loin", [-0.065, 0.42, 0], [0.075, 0.06, 0.062], B, k=0.026, rot=[0, 0, 26], **ag),
  ell("belly", [-0.005, 0.415, 0], [0.095, 0.072, 0.07], "@belly", k=0.03, kc=0.02, rot=[0, 0, 26]),
  ell("rump", [-0.11, 0.39, 0], [0.058, 0.06, 0.06], B, k=0.024, rot=[0, 0, -10], **ag),
]
# ---- the SMALL round head: a dark crown, the bare dark face, pale skin round the eyes and the muzzle
S += [
  ell("neck", [0.15, 0.565, 0], [0.036, 0.036, 0.032], B, k=0.018, bone="neck", **ag),
  ell("cranium", [0.198, 0.62, 0], [0.033, 0.031, 0.03], "@crown", k=0.014, bone="head", **ag),
  ell("crownTuft", [0.205, 0.64, 0], [0.02, 0.006, 0.018], "@crown", k=0.008, kc=0.005, rot=[0, 0, 18], bone="head", **ag),
  ell("cheek", [0.21, 0.6, 0.017], [0.014, 0.016, 0.009], "@crown", k=0.008, kc=0.005, rot=[0, -25, 0], mirror=True, bone="head", **ag),
  ell("face", [0.222, 0.612, 0], [0.018, 0.022, 0.021], "@face", k=0.008, kc=0.004, bone="head"),
  ell("eyeRingL", [0.231, 0.617, 0.012], [0.005, 0.009, 0.009], "@skin", kc=0.002, op="paint", mirror=True, bone="head"),
  ell("muzzle", [0.236, 0.594, 0], [0.016, 0.013, 0.014], "@skin", k=0.007, kc=0.004, bone="head"),
  ell("noseP", [0.25, 0.6, 0], [0.004, 0.005, 0.009], "@face", k=0.002, kc=0.0015, bone="head"),
  ell("nostril", [0.253, 0.597, 0.003], [0.0015, 0.0013, 0.002], "@nostril", k=0.001, kc=0.001, mirror=True, bone="head"),
  ell("mouth", [0.25, 0.588, 0], [0.006, 0.0012, 0.008], "@nostril", kc=0.001, op="paint", bone="head"),
  ell("jaw", [0.232, 0.583, 0], [0.016, 0.009, 0.013], "@belly", k=0.006, kc=0.004, bone="head"),
  ear("ear", [0.19, 0.622, 0.028], [-0.2, 0.3, 1], [-0.25, 1, 0], 0.01, 0.008, "@face", "@skin", cup=0.45, tip=0.7),
]
H0 = [0.2, 0.61, 0]; HS, HD = 1.18, [0.0, -0.035, 0.0]
def hmove(p): return [H0[i] + (p[i] - H0[i]) * HS + HD[i] for i in range(3)]
for sh in S:
    if sh.get("bone") in ("head", "neck") or sh["id"] == "ear":
        if sh["id"] == "neck": sh["c"] = [0.152, 0.548, 0]; sh["r"] = [0.042, 0.04, 0.037]; continue
        if "c" in sh: sh["c"] = hmove(sh["c"]); sh["r"] = [v * HS for v in sh["r"]]
        for k in ("root", "edge"):
            if k in sh: sh[k] = [hmove(p) for p in sh[k]]
        for k in ("k", "kc"):
            if k in sh: sh[k] *= HS
for sh in S:
    if "c" in sh: sh["c"][1] += DY
    for k in ("root", "edge"):
        if k in sh: sh[k] = [[p[0], p[1] + DY, p[2]] for p in sh[k]]
eyes_dy = DY
# ---- the LONG THIN LIMBS (aprim's monkey limbs, very slim, long fingers), dark; NO THUMB
# (round 2: the trunk a size bigger and deeper)
TC = [-0.02, 0.44 + DY, 0]
for sh in S:
    if sh.get("bone", "body") == "body" and sh["type"] == "ell":
        sh["c"] = [TC[i] + (sh["c"][i] - TC[i]) * (1.1 if i == 0 else 1.0) for i in range(3)]; sh["r"] = [sh["r"][0] * 1.1, sh["r"][1] * 1.16, sh["r"][2] * 1.14]
S += [s for s in monkey_limbs(F, 0.42, H=D, HAND="@hand", fur={"pat": "agouti", "hair": 0.6}, thick=1.12, fingers=1.6) if s["id"] not in ("thumb", "thigh", "delt")]
for sh in S:   # the upper arm golden like the trunk (the forearm, hands and the lower legs dark): no dark knob at the shoulder
    if sh["id"] == "arm": sh["color"] = B
# (aprim's thigh is an ellipsoid sized for a baboon's short femur: on this long one a tube, hip to knee)
hp, kn = F.J("legHLu"), F.J("legHLl")
S += [tube("thigh", [add(hp, [0.01, 0.01, 0]) + [0.036], lerp(hp, kn, 0.35) + [0.03], lerp(hp, kn, 0.75) + [0.022], kn + [0.019]], B, k=0.016, bone="legHLu", mirror=True, pat="agouti", hair=0.6)]
# ---- the PREHENSILE TAIL: long, thin, up and arched over the back, the end curled; the last third bare beneath
S += [cone("tailRoot", [-0.135, 0.395 + DY, 0], [TP[0][0] + 0.004, TP[0][1], 0], 0.014, 0.011, B, k=0.006, kc=0.004, bone="tail", **ag)]
S += [sweep_tail(TP, lambda g: 0.0105 - 0.0058 * g, "@tail", n=48, pat="agouti", bands=[[0.0, 0.8, "@tail"], [0.86, 1.0, "@limb"]], bandEdge=0.03, end="round")]

cols = {"body": "#b08a58", "belly": "#d8c4a0", "crown": "#3a2a1c", "limb": "#3a2c22", "tail": "#a07e52", "face": "#2e2420",
        "skin": "#9a7a6a", "nostril": "#140e0c", "hand": "#241c18", "eye": "#4a2c14", "lid": "#3a2a22", "leg": "#3a2c22", "foot": "#241c18"}
eyes = {"at": [0.2414, 0.5848 + DY, 0.0132], "from": [0.206, 0.584 + DY, 0.007], "r": 0.0057, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.66, "socket": 1.2}
about = ("GEOFFROY'S SPIDER MONKEY (Ateles geoffroyi; 2026-12-21, code/tools/creaturegen/rework/living3/spider_monkey.py, written whole on its own "
         "rig in its standing pose with mammalsA/aprim.py at a vervet's size, then scaled 1.15): ~0.45 m head and body, the tail ~0.8 m. "
         "VERY LONG THIN LIMBS, the arms the longest (the shoulders above the hips), a slim pot-bellied trunk, a SMALL round head with "
         "a short muzzle, the bare dark face with pale skin round the eyes and muzzle; a VERY LONG PREHENSILE TAIL arched up over the "
         "back, its tip curled, bare beneath at the end; long hooked hands with NO THUMB. Buff to golden-brown, the limbs, hands, feet "
         "and crown dark (black-handed), the belly paler. Forests of southern Mexico and Central America (Yucatan to Panama). "
         "Coats: golden, red-brown, dark.")
coats = [{"name": "golden"}, {"name": "golden"},
         {"name": "red-brown", "body": "#8e5a34", "tail": "#86542e", "belly": "#c09a74"},
         {"name": "dark", "body": "#4a3a2c", "tail": "#42342a", "belly": "#8a7460", "limb": "#1e1814", "crown": "#1e1814"}]
build(N, RIG, about, cols, S, eyes=eyes, extra={"coats": coats},
      mesh={"cell": 0.003, "tris": [8000, 2400], "focus": {"head": 6, "footFL": 3, "footFR": 3, "footHL": 3, "footHR": 3}})

d = read(MAM + N + ".json")
dlib.scale_def(d, K)
d["tail"]["path"] = [[round(x * K, 4), round(y * K, 4)] for x, y in d["tail"]["path"]]
d["sculpt"]["mesh"]["cell"] = round(0.003 * K, 4)
open(MAM + N + ".json", "w").write(dumps(d))
index("creatures/mammals/" + N, "creatures/mammals/")
check("creatures/mammals/" + N)
if "--shot" in sys.argv:
    face("creatures/mammals/" + N, N, 0.25, 0.6, 0.24, views="side,q", look=(0.6, 0.25, 1.8))
