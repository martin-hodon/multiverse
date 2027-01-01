# THE AYE-AYE (2026-12-19, rework/mammalsA): Daubentonia madagascariensis, written whole on its own rig in its standing
# pose (aprim.build, the sc/prim/gen way; the rig the ring-tailed lemur's numbers, crouched, the hind legs the longer).
# What makes it an aye-aye and not a lemur: a SHAGGY, dark coat of long coarse hairs grizzled with pale tips; a round head
# with a short, blunt, PALE face, a pink nose over a rodent's pair of chisel INCISORS; big round amber EYES set forward;
# HUGE, naked, black LEATHERY EARS standing up and out like a bat's; long thin fingers on the hands and the bony, skeletal
# MIDDLE FINGER twice as long and a third as thick as the others; a big BUSHY tail longer than the body, its hairs long and
# sparse, carried out behind and drooping.
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aprim import *

N = "aye-aye"
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 30, "graze": 0.3, "shy": 9, "print": "paw",
    "rear": [-0.08, 0.25, 0, 0.11, 0.075, 0.075], "front": [0.075, 0.2, 0, 0.1, 0.068, 0.065],
    "neck": [0.15, 0.215, 0, 0.198, 0.238, 0, 0.042, 0.037],
    "head": [0.212, 0.25, 0, 0.04],
    "muzzle": [0.232, 0.243, 0, 0.26, 0.236, 0, 0.02, 0.015], "nose": [0.264, 0.237, 0, 0.007],
    "eyes": [0.24, 0.257, 0.02, 0.009],
    "legs": {"front": [0.095, 0.175, 0.044, 0.08], "hind": [-0.105, 0.225, 0.047, 0.1], "radii": [0.021, 0.015, 0.011],
             "foot": [0.025, 0.008, 0.012], "kneeF": -1, "kneeH": 1, "bend": [1.03, 1.1], "toe": 0.012},
    "tail": {"path": [[-0.185, 0.265], [-0.26, 0.3], [-0.34, 0.31], [-0.41, 0.28], [-0.47, 0.22], [-0.51, 0.15]], "r1": 0.03, "r2": 0.03, "sway": 7, "speed": 0.45},
    "gaits": {"walk": {"offsets": DIAG}},
}
# (review 2: lower on its legs -- everything above the legs 3 cm down, the legs' upper bones shortened with them)
DY = -0.03
for k_ in ("rear", "front", "head", "nose", "eyes"): RIG[k_][1] += DY
for k_ in ("neck", "muzzle"): RIG[k_][1] += DY; RIG[k_][4] += DY
for k_ in ("front", "hind"):
    L_ = RIG["legs"][k_]; f_ = (L_[1] + DY) / L_[1]; L_[1] += DY; L_[3] = round(L_[3] * f_, 4)
RIG["tail"]["path"] = [[x, y + DY] for x, y in RIG["tail"]["path"]]
F = frames(N, RIG)
S = []
H, FC = "@body", "@face"
sh = {"pat": "shag", "fleece": {"amp": 0.0035, "size": 0.011}}
limbfur = {"pat": "shag"}

# ---- the trunk: crouched, shaggy, the rump high; long guard hairs along the back
S += [
  ell("chest", [0.06, 0.197, 0], [0.075, 0.062, 0.052], H, k=0.026, rot=[0, 0, -8], **sh),
  ell("loin", [-0.025, 0.228, 0], [0.078, 0.056, 0.052], H, k=0.026, rot=[0, 0, -16], **sh),
  ell("rump", [-0.09, 0.252, 0], [0.064, 0.062, 0.058], H, k=0.026, rot=[0, 0, -14], **sh),
  ell("shag", [0.0, 0.262, 0], [0.11, 0.022, 0.04], "@shag", k=0.02, kc=0.016, rot=[0, 0, -12], **sh),
  ell("belly", [0.005, 0.182, 0], [0.085, 0.026, 0.037], "@belly", k=0.016, kc=0.012, rot=[0, 0, -14]),
  ell("brisket", [0.11, 0.178, 0], [0.035, 0.035, 0.033], "@belly", k=0.016, kc=0.012),
]
# ---- the head: round, a short pale face, big forward eyes, pink nose, the incisors; the huge bat ears
S += [
  ell("neck", [0.163, 0.224, 0], [0.046, 0.036, 0.034], H, k=0.02, bone="neck", **sh),
  ell("throat", [0.178, 0.208, 0], [0.03, 0.022, 0.025], "@belly", k=0.014, kc=0.01, bone="neck"),
  ell("cranium", [0.21, 0.258, 0], [0.04, 0.038, 0.038], H, k=0.016, bone="head", **sh),
  ell("face", [0.232, 0.248, 0], [0.028, 0.028, 0.031], FC, k=0.012, kc=0.007, bone="head"),
  ell("cheek", [0.226, 0.238, 0.02], [0.022, 0.018, 0.013], FC, k=0.01, kc=0.006, mirror=True, bone="head", hair=0.6),
  cone("brow", [0.247, 0.268, 0.016], [0.247, 0.268, -0.016], 0.006, 0.006, FC, k=0.005, kc=0.004, bone="head"),
  ell("muzzle", [0.25, 0.238, 0], [0.016, 0.014, 0.016], FC, k=0.008, kc=0.005, bone="head"),
  ell("nose", [0.264, 0.239, 0], [0.006, 0.0075, 0.009], "@nose", k=0.004, kc=0.003, bone="head"),
  ell("nostril", [0.2695, 0.2375, 0.0035], [0.0015, 0.0025, 0.0018], "@nostril", k=0.001, kc=0.001, rot=[0, 0, -20], mirror=True, bone="head"),
  ell("lip", [0.259, 0.229, 0], [0.01, 0.005, 0.011], FC, k=0.004, kc=0.003, bone="head"),
  ell("jaw", [0.243, 0.226, 0], [0.019, 0.01, 0.016], FC, k=0.006, kc=0.004, bone="head"),
  # the rodent's incisors: a chisel pair from under the nose, and the lower pair meeting them
  cone("incisor", [0.2635, 0.2305, 0.0021], [0.2675, 0.2225, 0.0021], 0.0026, 0.0019, "@tooth", k=0.0008, kc=0.0006, mirror=True, bone="head"),
  cone("incisorLo", [0.2605, 0.2185, 0.0019], [0.265, 0.2225, 0.0019], 0.0018, 0.0014, "@tooth", k=0.0008, kc=0.0006, mirror=True, bone="head"),
  ell("eyeRing", [0.243, 0.258, 0.019], [0.012, 0.011, 0.01], "@ring", kc=0.003, op="paint", mirror=True, bone="head"),
  ell("mouth", [0.258, 0.226, 0], [0.007, 0.0015, 0.009], "@nostril", kc=0.001, op="paint", bone="head"),
  # the EARS: huge, naked, black, standing up and out and turned forward
  ear("ear", [0.203, 0.274, 0.026], [-0.05, 0.75, 0.65], [-1, 0.15, 0.25], 0.09, 0.05, "@ear", "@earIn", cup=0.6, tip=0.8, thick=0.0012),
]
# (review 2: the trunk and head down DY; the HEAD 1.28 as big about the neck's end -- an aye-aye is large-headed)
HS, PIV = 1.28, [0.198, 0.238 + DY, 0.0]
def _mv(q, head):
    q = [q[0], q[1] + DY, q[2]] + list(q[3:])
    if head: q = [PIV[i] + (q[i] - PIV[i]) * HS for i in range(3)] + [x * HS for x in q[3:4]] + list(q[4:])
    return [round(x, 5) for x in q]
for s_ in S:
    hd = s_.get("bone") == "head"
    for k_ in ("c", "a", "b"):
        if isinstance(s_.get(k_), list): s_[k_] = _mv(s_[k_], hd)[:3]
    for k_ in ("pts",):
        if k_ in s_: s_[k_] = [_mv(q, hd) for q in s_[k_]]
    for k_ in ("root", "edge"):
        if k_ in s_: s_[k_] = [_mv(q, hd)[:3] for q in s_[k_]]
    if hd:
        if isinstance(s_.get("r"), list): s_["r"] = [round(x * HS, 5) for x in s_["r"]]
        elif isinstance(s_.get("r"), (int, float)): s_["r"] = round(s_["r"] * HS, 5)
        for k_ in ("ra", "rb", "k", "kc", "thick", "innerRim"):
            if isinstance(s_.get(k_), (int, float)): s_[k_] = round(s_[k_] * HS, 5)
        if isinstance(s_.get("fair"), dict): s_["fair"] = {**s_["fair"], "r": s_["fair"]["r"] * HS}
S += monkey_limbs(F, 0.42, H="@body", HAND="@hand", thick=1.35, fingers=1.7, fur=limbfur)
# the MIDDLE FINGER: thin and bony, half as long again (fing1 and fing2 are the middle pair: fing2 the third digit)
for s_ in S:
    if s_["id"] == "fing2":
        a, b = s_["a"], s_["b"]
        s_["b"] = [a[0] + (b[0] - a[0]) * 1.55, b[1] + 0.0004, a[2] + (b[2] - a[2]) * 1.55]
        s_["ra"], s_["rb"] = round(s_["ra"] * 0.42, 5), round(s_["rb"] * 0.32, 5)
        s_["k"] = 0.0006
    if s_["id"] == "fing1": s_["b"] = [s_["a"][0] + (s_["b"][0] - s_["a"][0]) * 0.9, s_["b"][1], s_["b"][2]]
S += [sph("fing2tip", None, 0.0012, "@nail", k=0.0004, bone="footFL", mirror=True)]
for s_ in S:
    if s_["id"] == "fing2": S[-1]["c"] = [s_["b"][0] + 0.001, s_["b"][1] - 0.0004, s_["b"][2]]
# ---- the tail: big and bushy, the hairs long and sparse, carried out and drooping
P = RIG["tail"]["path"]
S += [cone("tailRoot", [-0.16, 0.232 + DY, 0], [P[0][0] + 0.004, P[0][1], 0], 0.032, 0.026, H, k=0.012, kc=0.006, bone="tail", **sh)]
S += [sweep_tail(P, lambda g: 0.03 + 0.012 * math.sin(min(1.0, g * 1.6) * math.pi / 2) - (0.03 * ((g - 0.8) / 0.2) ** 2 if g > 0.8 else 0),
                 "@tail", n=24, pat="shag", fleece={"amp": 0.008, "size": 0.014})]

cols = {"body": "#2e2824", "shag": "#3a342e", "belly": "#4a433c", "face": "#7a7266", "nose": "#c8a090", "nostril": "#2a1814", "tooth": "#e8c88a",
        "ear": "#151313", "earIn": "#3a3230", "ring": "#3a322c", "hand": "#1e1a18", "nail": "#3a3430", "tail": "#2a2420", "eye": "#c88a28", "lid": "#2a2420",
        "leg": "#2e2824", "foot": "#1e1a18"}
eyes = {"at": _mv([0.245, 0.259, 0.0185], True)[:3], "from": _mv([0.212, 0.259, 0.008], True)[:3], "r": round(0.0085 * HS, 5), "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.62, "socket": 1.15}
about = ("THE AYE-AYE (2026-12-19, code/tools/creaturegen/rework/mammalsA/aye_aye.py, written whole on its own rig in its standing pose): "
         "~0.4 m head and body, the tail ~0.5 m, crouched on longer hind legs. A SHAGGY dark coat of long coarse hairs grizzled pale "
         "at the tips; a round head, a short blunt PALE face, a pink nose over a rodent's pair of chisel INCISORS (upper and lower); "
         "big forward amber EYES; HUGE naked black LEATHERY EARS standing up and out; long thin fingers and the skeletal MIDDLE "
         "FINGER, half as long again and a third as thick; a big BUSHY tail of long sparse hair carried out behind and drooping. "
         "Coats: dark, browner.")
coats = [{"name": "dark"}, {"name": "dark"}, {"name": "brown", "body": "#3e342a", "shag": "#4a4036", "tail": "#3a3028", "belly": "#6a5e50"}]
build(N, RIG, about, cols, S, eyes=eyes, extra={"coats": coats},
      mesh={"cell": 0.0032, "tris": [7800, 2500], "focus": {"head": 6, "footFL": 4.5, "footFR": 4.5, "footHL": 4, "footHR": 4}})
