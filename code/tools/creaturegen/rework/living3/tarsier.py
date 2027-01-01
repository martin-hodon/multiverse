# THE TARSIER (Tarsiidae, after the Philippine tarsier Carlito syrichta; 2026-12-20, rework/living3/tarsier.py). Round 2
# (the review: "reads as a mouse with big eyes"): now on the JERBOA's plan (small/jerboa.py) -- a biped rig held HALF
# UPRIGHT, the sculpt written in the STANDING pose and carried back onto each bone's rest frame (sc/prim/gen/sk.py Frames).
# What makes it a tarsier: tiny (12 cm head-body), SITTING UP, the trunk tipped ~55 degrees, on hind legs FOLDED LIKE A
# FROG'S -- a thick long thigh forward, a long shin back down to the heel, and the very long TARSAL FOOT (what it is named
# for) flat forward on the ground with long padded toes; ENORMOUS round forward EYES, each as big as its brain, side by
# side filling the face; a round head on hardly any neck that turns far round, a tiny muzzle; big thin rounded ears;
# SHORT arms held in front, LONG thin FINGERS ending in round pads; a long thin nearly naked TAIL (twice the body) hanging
# down behind and trailing on the ground, a sparse tuft toward its end. Soft grey-buff fur, a paler belly. It hops.
import sys, os, copy, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from l3lib import check, shot, index, face
import slib
from slib import ell, cone, paint, ear_fin, whiskers, add, sub, lerp, nrm, cross, save_rig, finish
sys.path.insert(0, os.path.join(slib.CG, "sc", "prim", "gen"))
from sk import Frames, r4 as skr4   # noqa: E402

TAILP = [[-0.034, 0.034], [-0.05, 0.016], [-0.075, 0.006], [-0.12, 0.004], [-0.18, 0.005], [-0.235, 0.008]]
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 80, "graze": 0.2, "shy": 9, "print": "paw", "biped": True,
    "hop": {"period": 0.36, "h": 0.06, "sync": True},
    "rear": [-0.012, 0.044, 0, 0.03, 0.027, 0.025], "front": [0.016, 0.074, 0, 0.022, 0.022, 0.02],
    "neck": [0.022, 0.084, 0, 0.032, 0.097, 0, 0.016, 0.016],
    "head": [0.038, 0.112, 0, 0.024],
    "muzzle": [0.054, 0.106, 0, 0.062, 0.104, 0, 0.008, 0.006], "nose": [0.063, 0.105, 0, 0.0025],
    "ears": [0.03, 0.128, 0.014, 0.024, 0.148, 0.024, 0.009, 0.002],
    "eyes": [0.053, 0.114, 0.0105, 0.0104],
    "legs": {"front": [0.03, 0.06, 0.01, 0.02], "hind": [-0.014, 0.042, 0.016, 0.018], "radii": [0.011, 0.0052, 0.003],
             "foot": [0.03, 0.0028, 0.0045], "ankle": 0.0038, "kneeH": 1, "bend": [1, 1.5], "toe": 0.024, "thigh": 1.25},
    "tail": {"path": TAILP, "r1": 0.0026, "r2": 0.0014, "sway": 5, "speed": 0.4},
    "extras": [
        {"id": "armL", "parent": "body", "from": [0.024, 0.07, 0.012], "to": [0.04, 0.054, 0.013], "r1": 0.004, "r2": 0.003, "anim": {"axis": "z", "deg": 8, "speed": 0.7, "phase": 0.6, "amp": 1}},
        {"id": "armR", "parent": "body", "from": [0.024, 0.07, -0.012], "to": [0.04, 0.054, -0.013], "r1": 0.004, "r2": 0.003, "anim": {"axis": "z", "deg": 8, "speed": 0.7, "phase": 0.6, "amp": 1}},
    ],
    "gaits": {"walk": {"offsets": [0, 0, -1.88, -1.88], "stride": 0.018, "lift": 0.012, "bob": 0}, "run": {"offsets": [0, 0, -1.88, -1.88], "stride": 0.026, "lift": 0.018, "bob": 0}},
}
cols = {"body": "#8e7a62", "belly": "#c4bcae", "head": "#8a7860", "cheek": "#9c8a72", "muzzle": "#a69680", "pad": "#b0a08c", "chin": "#c8c0b2",
        "nose": "#6a5650", "ear": "#a0887a", "earIn": "#c4aa9c", "leg": "#8e7c66", "foot": "#9c8672", "hand": "#9c8672", "tail": "#9a8a7e",
        "tuft": "#8a7864", "lid": "#6a5846", "eye": "#c08a30", "whisker": "#3a322a", "padTip": "#b89a88", "ring": "#7a6650", "brow": "#a89882"}
save_rig("tarsier", RIG, cols)
F = Frames("tarsier")
S = []
B, Bl = "@body", "@belly"
# ---- the trunk, SITTING UP: a pear tipped ~55 degrees, the haunch the heaviest, a pale front
S += [ell("haunch", [-0.01, 0.045, 0], [0.026, 0.025, 0.019], B, k=0.014, rot=[0, 0, -35], bone="body", hair=0.7, pat="agouti"),
      ell("torso", [0.004, 0.058, 0], [0.019, 0.028, 0.02], B, k=0.012, rot=[0, 0, -55], bone="body", hair=0.7, pat="agouti"),
      ell("chest", [0.017, 0.073, 0], [0.016, 0.019, 0.018], B, k=0.008, rot=[0, 0, -50], bone="body", hair=0.7, pat="agouti"),
      ell("belly", [0.013, 0.054, 0], [0.011, 0.025, 0.016], Bl, k=0.007, kc=0.0035, rot=[0, 0, -52], bone="body"),
      ell("bib", [0.026, 0.074, 0], [0.008, 0.013, 0.013], Bl, k=0.005, kc=0.003, rot=[0, 0, -40], bone="body")]
# ---- the neck and the ROUND HEAD: the huge eyes (below), a tiny muzzle and nose, a flat brow
S += [cone("neck", [0.02, 0.08, 0], [0.034, 0.1, 0], 0.015, 0.015, B, k=0.007, bone="neck", pat="agouti"),
      ell("throat", [0.03, 0.088, 0], [0.011, 0.01, 0.012], Bl, k=0.004, kc=0.002, bone="neck"),
      ell("cranium", [0.035, 0.114, 0], [0.023, 0.022, 0.0245], "@head", k=0.008, bone="head", hair=0.7, pat="agouti"),
      ell("cheek", [0.045, 0.104, 0.011], [0.013, 0.012, 0.011], "@cheek", k=0.005, bone="head", mirror=True),
      ell("muzzle", [0.057, 0.103, 0], [0.0072, 0.0055, 0.0068], "@muzzle", k=0.0035, kc=0.0018, bone="head"),
      ell("nose", [0.0638, 0.1056, 0], [0.0024, 0.0022, 0.0034], "@nose", k=0.0012, kc=0.0006, bone="head", wet=0.3),
      ell("lip", [0.0595, 0.0985, 0], [0.0055, 0.0025, 0.006], "@pad", k=0.0016, kc=0.0008, bone="head"),
      ell("brow", [0.049, 0.1255, 0], [0.008, 0.004, 0.016], "@brow", k=0.004, kc=0.002, bone="head"),
      whiskers([0.06, 0.102, 0.005], [0.012, 0.02], "@whisker", rows=2, per=3, r=0.00012)]
E = [0.0525, 0.1145, 0.0108]
S += [paint("eyeRim", add(E, [-0.0008, 0, 0.0002]), [0.0062, 0.0098, 0.0098], "@ring", 0.0012, bone="head", mirror=True)]
up = nrm([-0.25, 1, 0.45]); fc = nrm([0.9, 0.0, 0.45])
S += [ear_fin("ear", [0.028, 0.127, 0.0135], up, nrm(cross(up, fc)), 0.02, 0.0095, fc, "@ear", "@earIn", 0.0005, cup=0.55, tipness=0.95, root_half=0.7, n=17)]
# ---- the SHORT ARMS held in front, the LONG FINGERS hanging forward and down, round PADS at their tips
S += [cone("uarm", [0.023, 0.07, 0.0125], [0.033, 0.06, 0.0145], 0.0042, 0.0032, B, k=0.002, bone="armL", mirror=True),
      cone("farm", [0.033, 0.06, 0.0145], [0.041, 0.054, 0.0135], 0.0032, 0.0025, B, k=0.0015, bone="armL", mirror=True),
      ell("palm", [0.043, 0.052, 0.0132], [0.0035, 0.0028, 0.0028], "@hand", k=0.001, bone="armL", mirror=True)]
for i, (dz, L) in enumerate(((-0.003, 0.011), (-0.001, 0.013), (0.001, 0.0145), (0.003, 0.012))):
    a = [0.0445, 0.0515, 0.0132 + dz * 0.6]; dv = nrm([0.55, -0.8, dz * 25]); b = add(a, [dv[0] * L, dv[1] * L, dv[2] * L * 0.3])
    S += [cone(f"fing{i}", a, b, 0.0008, 0.00065, "@hand", k=0.0004, kc=0.0002, bone="armL", mirror=True),
          ell(f"fpad{i}", add(b, [0.0004, -0.0006, 0]), [0.0017, 0.0017, 0.0015], "@padTip", k=0.0004, kc=0.0002, bone="armL", mirror=True)]
# ---- the HIND LEGS folded like a frog's, as the IK folds them standing: a THICK thigh, a long shin back to the heel, the
#      very long TARSAL FOOT flat forward on the ground, long padded toes (the 4th longest), the opposable big toe
hp, kn, an = F.J("legHLu"), F.J("legHLl"), F.end("legHLl")
dd = [kn[0] - hp[0], kn[1] - hp[1]]; th = math.degrees(math.atan2(dd[0], -dd[1]))
S += [ell("thigh", add(lerp(hp, kn, 0.5), [0, 0, 0.004]), [0.0105, 0.019, 0.0085], B, k=0.005, rot=[0, 0, th], bone="legHLu", mirror=True, hair=0.7, pat="agouti"),
      cone("knee", add(lerp(hp, kn, 0.8), [0, 0, 0.003]), add(kn, [0, 0, 0.002]), 0.0085, 0.0055, "@leg", k=0.004, bone="legHLu", mirror=True),
      cone("shank", kn, add(an, [0, 0.001, 0]), 0.0055, 0.0034, "@leg", k=0.0025, bone="legHLl", mirror=True)]
fx, fz = an[0], an[2]
S += [paint("thighLine", add(lerp(hp, kn, 0.5), [0, 0, 0.012]), [0.004, 0.02, 0.006], "@ring", 0.003, rot=[0, 0, th + 12], bone="legHLu", mirror=True)]
S += [ell("heel", [fx - 0.001, 0.0045, fz], [0.005, 0.004, 0.0036], "@leg", k=0.002, kc=0.001, bone="footHL", mirror=True),
      cone("tarsus", [fx, 0.004, fz], [fx + 0.034, 0.0034, fz], 0.0036, 0.003, "@foot", k=0.0016, kc=0.0008, bone="footHL", mirror=True)]
x0 = fx + 0.034
for j, (dz, L) in enumerate(((-0.0045, 0.009), (-0.0015, 0.0115), (0.0015, 0.0125), (0.0045, 0.0105))):
    a = [x0 - 0.001, 0.0028, fz + dz * 0.6]; b = [a[0] + L, 0.0018, fz + dz * 1.5]
    S += [cone(f"toe{j}", a, b, 0.0011, 0.0008, "@foot", k=0.0005, kc=0.0002, bone="footHL", mirror=True),
          ell(f"tpad{j}", add(b, [0.0008, 0, 0]), [0.002, 0.0012, 0.002], "@padTip", k=0.0004, kc=0.0002, bone="footHL", mirror=True)]
S += [cone("hallux", [x0 - 0.006, 0.003, fz - 0.003], [x0 + 0.001, 0.0018, fz - 0.0095], 0.0012, 0.0009, "@foot", k=0.0005, kc=0.0002, bone="footHL", mirror=True)]
S = [skr4(F.to_rest(s)) if s.get("type") in ("ell", "cone", "sphere", "horn", "tube") else s for s in S]
# ---- THE TAIL (rest frame): thin and naked, hanging down behind and trailing on the ground, a sparse tuft toward its end
m = len(TAILP) - 2
M = [[(TAILP[i][0] + TAILP[i + 1][0]) / 2, (TAILP[i][1] + TAILP[i + 1][1]) / 2] for i in range(len(TAILP) - 1)]
def tpt(g):
    i = min(m - 1, int(g * m)); t = g * m - i
    A = TAILP[0] if i == 0 else M[i]; Bp = TAILP[-1] if i == m - 1 else M[i + 1]; C = TAILP[i + 1]
    return [(1 - t) ** 2 * A[j] + 2 * t * (1 - t) * C[j] + t * t * Bp[j] for j in range(2)]
def trad(g):
    return 0.0013 + 0.0014 * (1 - g) ** 2 + 0.0016 * max(0.0, (g - 0.62) / 0.38) ** 0.8 * (1 - 0.7 * max(0.0, (g - 0.94) / 0.06))
pts = [[-0.026, 0.04, 0, 0.0034]] + [[*tpt(i / 30), 0, trad(i / 30)] for i in range(31)]
S += [{"id": "tail", "type": "sweep", "bones": ["tail"] + [f"tail{i}" for i in range(1, m)], "pts": slib.r4(pts), "k": 0.0015, "kc": 0.0004,
       "color": "@tail", "bands": [[0.0, 0.62, "@tail"], [0.66, 1.0, "@tuft"]], "bandEdge": 0.004, "end": "point"}]
eyes = {"at": E, "from": [E[0] - 0.02, E[1] - 0.001, E[2] - 0.002], "r": 0.0104, "iris": "@eye", "pupil": "round", "lid": "@lid",
        "sink": 0.36, "socket": 1.0, "color": "#6a4214"}
coats = [{"name": "grey-buff"}, {"name": "grey-buff"},
         {"name": "ochre", "body": "#9a7a52", "head": "#987850", "cheek": "#a88a62", "leg": "#9a7c58", "tail": "#a08870", "tuft": "#8a6e4c"}]
about = ("THE TARSIER (Philippine tarsier, Carlito syrichta; 2026-12-20, code/tools/creaturegen/rework/living3/tarsier.py, written whole in its "
         "standing pose on the jerboa's biped plan, sk.py Frames): 12 cm head-body SITTING UP, the trunk tipped ~55 degrees, on hind legs "
         "folded like a frog's -- a thick thigh, a long shin, and the elongated TARSAL FOOT flat forward on the ground with long padded "
         "toes; ENORMOUS round forward EYES, each as big as its brain, side by side filling the face; a round head on hardly any neck "
         "that turns far round, a tiny muzzle; big thin rounded ears; short arms held in front with LONG thin FINGERS ending in round "
         "pads; a long thin naked tail (22 cm) hanging down behind and trailing on the ground, a sparse tuft toward its end. Soft "
         "grey-buff fur, a paler belly. It hops. Coats: grey-buff, ochre. Southeast Asian islands (Philippines, Borneo, Sulawesi, Sumatra).")
finish("tarsier", copy.deepcopy(RIG), cols, S, eyes, about, coats=coats, shade={"back": 0.95, "belly": 1.08, "on": "@body"},
       mesh={"tris": [6000, 1600], "cell": 0.0011, "focus": {"head": 6, "earL": 3, "footHL": 3, "armL": 3}}, scx={"patScale": 0.05})
index("creatures/mammals/tarsier", "creatures/mammals/")
check("creatures/mammals/tarsier")
if "--shot" in sys.argv: face("creatures/mammals/tarsier", "tarsier", 0.04, 0.095, 0.1, views="side,q", look=(1.8, 0.25, 0.8))
