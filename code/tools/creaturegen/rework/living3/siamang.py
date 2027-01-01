# THE SIAMANG (Symphalangus syndactylus; 2026-12-21, rework/living3/siamang.py): the gibbon's plan (bigmam/gibbon.py's body,
# taken here and changed; bigmam/bigB_lib.py imported, not copied), written whole on its own rig in its standing pose at the
# lar gibbon's size, then scaled K. What makes it a SIAMANG and not a lar: the BIGGEST gibbon (~0.85 m head and body, 10-12
# kg), stockier, ALL BLACK shaggy fur (no white face ring, black hands and feet), a dark flat face; and the great bare
# grey-pink THROAT SAC under the chin, blown up to the size of its head when it calls (shown inflated). No tail. On the
# ground it walks upright with the very long arms raised (the gibbon's rig). Forests of Sumatra and the Malay peninsula.
import math, sys, os, json
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bigmam"))
from bigB_lib import *                                   # noqa: F401,F403
sys.path.insert(0, os.path.join(CG, "dozen")); import dlib
sys.path.insert(0, HERE); from l3lib import index, check, face

N = "siamang"
K = 1.42         # written at the lar's size, then scaled K (~0.85 m head and body)

SH = [0.075, 0.655, 0.085]                    # the left shoulder (posed = root space: the arm extras hang on the root)
def unit(v): l = math.sqrt(sum(x * x for x in v)); return [x / l for x in v]
EL = add(SH, [x * 0.26 for x in unit([-0.12, 0.08, 0.99])])      # the elbow: up and out
WR = add(EL, [x * 0.29 for x in unit([0.1, 0.94, 0.3])])        # the wrist: out and up, above the head
HT = add(WR, [x * 0.15 for x in unit([0.08, 0.9, 0.3])])       # the fingertips
mz = lambda p: [p[0], p[1], -p[2]]
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 24, "graze": 0.2, "shy": 8, "print": "paw", "biped": True,
    "rear": [0.0, 0.42, 0, 0.08, 0.08, 0.07], "front": [0.055, 0.6, 0, 0.08, 0.1, 0.085],
    "neck": [0.085, 0.67, 0, 0.105, 0.71, 0, 0.035, 0.03],
    "head": [0.125, 0.75, 0, 0.045],
    "muzzle": [0.15, 0.735, 0, 0.18, 0.722, 0, 0.022, 0.017], "nose": [0.183, 0.728, 0, 0.005],
    "eyes": [0.17, 0.755, 0.015, 0.006],
    "legs": {"front": [0.08, 0.6, 0.08, 0.2], "hind": [0.0, 0.4, 0.06, 0.18], "radii": [0.034, 0.024, 0.017],
             "foot": [0.06, 0.016, 0.024], "kneeH": 1, "bend": [1, 1.12], "toe": 0.04, "thigh": 1.1},
    "extras": [
      {"id": "arm", "parent": "body", "from": SH, "to": WR, "r1": 0.025, "r2": 0.018, "mirror": True,
       "anim": {"axis": "x", "deg": 7, "speed": 0.8, "phase": 0.0, "amp": 1}},
    ],
    "gaits": {"walk": {"stride": 0.16, "lift": 0.06, "bob": 0.012}, "run": {"stride": 0.26, "lift": 0.1}},
}
open(MAM + N + ".json", "w").write(dumps({"name": N, "_about": "(rig)", **RIG, "c": {"body": "#806040"}}))
index("creatures/mammals/" + N, "creatures/mammals/")   # (t_frames reads only indexed species)
F = frames(N, RIG)
S = []
H, FC, W = "@body", "@face", "@ring"
fur = {"pat": "shag"}

# ---- the trunk: upright, slim, a deep narrow chest under broad shoulders; no tail
S += [
  ell("chest", [0.048, 0.585, 0], [0.088, 0.12, 0.096], H, k=0.03, rot=[0, 0, -16], **fur),
  ell("shoulders", [0.062, 0.652, 0], [0.058, 0.052, 0.108], H, k=0.025, **fur),
  ell("belly", [0.02, 0.48, 0], [0.072, 0.095, 0.08], H, k=0.03, rot=[0, 0, -16], **fur),
  ell("pelvis", [-0.01, 0.415, 0], [0.07, 0.066, 0.08], H, k=0.03, **fur),
  ell("callus", [-0.06, 0.39, 0.015], [0.012, 0.016, 0.012], "@pad", k=0.005, kc=0.004, mirror=True, seat={"from": [0.0, 0.39, 0.015], "out": -0.09}),
]
# ---- the head: small and round on a short neck, the black face in its white ring
S += [
  ell("neck", [0.09, 0.69, 0], [0.045, 0.045, 0.045], H, k=0.02, bone="neck", **fur),
  sph("cranium", [0.106, 0.76, 0], 0.052, H, k=0.02, bone="head", **fur),
  ell("crownFur", [0.094, 0.8, 0], [0.046, 0.024, 0.046], H, k=0.018, kc=0.012, bone="head", **fur),
  ell("cheekFur", [0.1, 0.738, 0.034], [0.036, 0.036, 0.024], H, k=0.016, kc=0.012, mirror=True, bone="head", **fur),
  # the face: flat and black, a small rounded muzzle, the nose flat on it
  ell("face", [0.15, 0.742, 0], [0.018, 0.028, 0.024], FC, k=0.008, kc=0.005, bone="head"),
  cone("brow", [0.162, 0.763, 0.013], [0.162, 0.763, -0.013], 0.0055, 0.0055, FC, k=0.004, kc=0.003, bone="head"),
  ell("muzzle", [0.16, 0.724, 0], [0.016, 0.014, 0.017], FC, k=0.007, kc=0.004, bone="head"),
  ell("nose", [0.172, 0.735, 0], [0.005, 0.007, 0.009], FC, k=0.003, kc=0.002, bone="head"),
  ell("nostril", [0.1765, 0.732, 0.003], [0.002, 0.0025, 0.002], "@nostril", k=0.001, kc=0.001, mirror=True, bone="head"),
  ell("lip", [0.171, 0.714, 0], [0.007, 0.005, 0.011], FC, k=0.003, kc=0.002, bone="head"),
  ell("mouth", [0.175, 0.718, 0], [0.006, 0.0015, 0.009], "@nostril", kc=0.001, op="paint", bone="head"),
]
# the WHITE RING: a band of pale fur all round the face (brow, cheeks, chin), each tuft seated on the skull's surface
for j in range(16):
    a = 2 * math.pi * j / 16
    y = 0.744 + 0.038 * math.sin(a); z = 0.034 * math.cos(a)
    if z < -0.001: continue                                   # (mirrored: the left half and the middle)
    dy = y - 0.76
    x = 0.106 + math.sqrt(max(0.0, 0.052 ** 2 - dy ** 2 - z ** 2)) - 0.002
    if y < 0.72: x = max(x, 0.15)                             # (the chin: under the muzzle)
    S += [sph(f"ring{j}", [x, y, z], 0.0115, W, k=0.008, kc=0.006, bone="head", mirror=z > 0.001, hair=0.7)]
# ---- the arms: VERY LONG, raised up and out; the long hook hands white
S += [
  tube("uarm", [SH + [0.044], lerp(SH, EL, 0.5) + [0.038], EL + [0.031]], H, k=0.012, bone="armL", mirror=True, **fur),
  cone("farm", EL, WR, 0.031, 0.021, H, k=0.01, bone="armL", mirror=True, **fur),
  sph("elbow", EL, 0.031, H, k=0.01, bone="armL", mirror=True, **fur),
  ell("delt", add(SH, [0, 0.005, 0.008]), [0.045, 0.045, 0.042], H, k=0.015, mirror=True, **fur),
  cone("hand", WR, lerp(WR, HT, 0.55), 0.018, 0.015, "@hand", k=0.006, kc=0.004, bone="armL", mirror=True, hair=0.5),
]
# the four long fingers: a hook, curled a little toward the palm (inward, -z)
hd = unit([HT[i] - WR[i] for i in range(3)])
for j in range(4):
    off = [(j - 1.5) * 0.007, 0, (j - 1.5) * -0.003]
    b0 = add(lerp(WR, HT, 0.5), off); b1 = add(lerp(WR, HT, 0.9), add(off, [0.012, 0, -0.004])); b2 = add(HT, add(off, [0.038, -0.03, -0.01]))
    S += [tube(f"fing{j}", [b0 + [0.0062], b1 + [0.0056], b2 + [0.0045]], "@hand", k=0.002, kc=0.0015, bone="armL", mirror=True)]
S += [cone("thumb", add(WR, [0.008, 0.01, -0.004]), add(WR, [0.02, 0.04, -0.016]), 0.0065, 0.005, "@hand", k=0.002, kc=0.0015, bone="armL", mirror=True)]
# ---- the legs: short, bent, the long white foot with its great toe apart
hp, kn, an = F.J("legHLu"), F.J("legHLl"), F.end("legHLl")
d = [kn[0] - hp[0], kn[1] - hp[1]]; th = math.degrees(math.atan2(d[0], -d[1]))
S += [
  ell("thigh", lerp(hp, kn, 0.45), [0.048, 0.105, 0.05], H, k=0.022, rot=[0, 0, th], bone="legHLu", mirror=True, **fur),
  cone("shank", kn, add(an, [0.002, 0.008, 0]), 0.034, 0.022, H, k=0.01, bone="legHLl", mirror=True, **fur),
]
fx, fz = an[0], an[2]
S += [
  ell("heel", [fx - 0.008, 0.017, fz], [0.02, 0.017, 0.016], "@hand", k=0.006, kc=0.004, bone="footHL", mirror=True),
  ell("sole", [fx + 0.035, 0.011, fz + 0.002], [0.045, 0.011, 0.02], "@hand", k=0.006, kc=0.004, bone="footHL", mirror=True),
  cone("hallux", [fx + 0.02, 0.01, fz - 0.016], [fx + 0.05, 0.007, fz - 0.035], 0.0065, 0.0055, "@hand", k=0.002, kc=0.0015, bone="footHL", mirror=True),
]
for j in range(4):
    z = fz - 0.006 + j * 0.008
    S += [cone(f"toe{j}", [fx + 0.072, 0.008, z], [fx + 0.105 - j * 0.004, 0.005, z + 0.002], 0.0052, 0.0045, "@hand", k=0.002, kc=0.0012, bone="footHL", mirror=True)]

# ---- STOCKIER than the lar: the trunk broader and deeper
for s_ in S:
    if s_["id"] in ("chest", "shoulders", "belly", "pelvis"): s_["r"] = [s_["r"][0] * 1.1, s_["r"][1] * 1.02, s_["r"][2] * 1.12]
    if s_["id"] in ("uarm", "farm", "thigh", "shank", "elbow"):
        if isinstance(s_.get("r"), list): s_["r"] = [v * 1.08 for v in s_["r"]]
        if "ra" in s_: s_["ra"] *= 1.1; s_["rb"] *= 1.1
        if "pts" in s_: s_["pts"] = [p[:3] + [p[3] * 1.1] for p in s_["pts"]]
        if s_["type"] == "sph": s_["r"] *= 1.1
# ---- the THROAT SAC: bare, grey-pink, blown up round under the chin and down over the throat (as big as the head),
#      a shine on the stretched skin; the chin's black fur round its top
S += [ell("sac", [0.148, 0.666, 0], [0.052, 0.052, 0.056], "@sac", k=0.02, kc=0.012, bone="neck", wet=0.25),
      ell("sacLow", [0.132, 0.636, 0], [0.04, 0.032, 0.046], "@sac", k=0.02, kc=0.012, bone="neck", wet=0.25),
      ell("sacFold", [0.17, 0.676, 0], [0.012, 0.02, 0.03], "@sacDk", kc=0.006, op="paint", bone="neck")]
cols = {"body": "#151311", "ring": "#1c1916", "face": "#2c2724", "nostril": "#060404", "hand": "#1a1614", "pad": "#2a2422",
        "sac": "#b49c98", "sacDk": "#8e7672", "eye": "#3a2412", "lid": "#2a2420", "leg": "#151311", "foot": "#1a1614", "tail": "#151311"}
eyes = {"at": [0.164, 0.752, 0.0135], "from": [0.125, 0.752, 0.008], "r": 0.0068, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.62, "socket": 1.15}
about = ("THE SIAMANG (Symphalangus syndactylus; 2026-12-21, code/tools/creaturegen/rework/living3/siamang.py, the gibbon's plan "
         "(bigmam/gibbon.py) on bigmam/bigB_lib.py, written in its standing pose at the lar's size, then scaled 1.42): the biggest "
         "gibbon, ~0.85 m head and body, ~1.5 m arm span, 10-12 kg, no tail. On the ground it walks upright on short legs with its VERY "
         "LONG ARMS raised up and out, the hook hands above its head; stockier than a lar; ALL BLACK shaggy fur, black face, hands and "
         "feet; the great bare grey-pink THROAT SAC under the chin, shown blown up as when it calls (as big as its head). Forests of "
         "Sumatra and the Malay peninsula. Coats: black.")
coats = [{"name": "black"}, {"name": "black"}]
build(N, RIG, about, cols, S, eyes=eyes, extra={"coats": coats},
      mesh={"cell": 0.004, "tris": [8000, 2600], "focus": {"head": 5, "neck": 3, "armL": 2.5, "armR": 2.5, "footHL": 2.5, "footHR": 2.5}})
d = read(MAM + N + ".json")
dlib.scale_def(d, K)
d["sculpt"]["mesh"]["cell"] = round(0.004 * K, 4)
open(MAM + N + ".json", "w").write(dumps(d))
check("creatures/mammals/" + N)
if "--shot" in sys.argv:
    face("creatures/mammals/" + N, N, 0.2, 1.02, 0.4, views="side,q", look=(1.6, 0.15, 1.0))
