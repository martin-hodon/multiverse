# THE SENEGAL GALAGO (lesser bushbaby, Galago senegalensis; 2026-12-21, rework/living3/galago.py): built on the
# tarsier's plan (living3/tarsier.py: a biped rig held half upright, the sculpt written in the STANDING pose and carried back
# onto each bone's rest frame by sc/prim/gen/sk.py Frames), then the whole scaled K. What makes it a galago and not a
# tarsier: a small grey-buff lemur-kin (15 cm head-body) with BIG round forward eyes (big, not the tarsier's monstrous
# ones), dark rings round them and a PALE NOSE STRIPE between; a short pointed muzzle; BIG THIN NAKED BAT-LIKE EARS, tall
# and rounded, ribbed, that it folds; LONG HIND LEGS folded under it (the foot long, not as long as a tarsier's); short
# arms with padded fingers; a LONG BUSHY TAIL (longer than the body), fuller and darker toward its end, hanging behind.
# Soft woolly grey-buff fur, paler yellowish beneath and on the limbs. It leaps. Coats: Senegal (grey-buff),
# Mohol (greyer), thick-tailed greater galago (browner, the tail very bushy, 2x the size).
import sys, os, copy, math, json
import sys; sys.path.append("/home/martin/store/apps/multiverse/code/tools/creaturegen"); from creaturefold import read
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from l3lib import check, shot, index, face
import slib
from slib import ell, cone, paint, ear_fin, whiskers, add, sub, lerp, nrm, cross, save_rig, finish
sys.path.insert(0, os.path.join(slib.CG, "sc", "prim", "gen"))
from sk import Frames, r4 as skr4   # noqa: E402

from lemurlib import bushy_path_tail   # noqa: E402

TAILP = [[-0.034, 0.036], [-0.052, 0.02], [-0.072, 0.011], [-0.11, 0.009], [-0.16, 0.012], [-0.205, 0.022], [-0.235, 0.036]]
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
cols = {"body": "#9a8e7c", "belly": "#e0d4b4", "head": "#988c7a", "cheek": "#b0a690", "muzzle": "#b8ae9a", "pad": "#c8bea8", "chin": "#e6dcc4",
        "nose": "#4a3a36", "ear": "#b4a296", "earIn": "#d2bcb0", "earRib": "#9a8478", "leg": "#c8b48c", "foot": "#a8927e", "hand": "#a8927e",
        "tail": "#8a7c68", "tuft": "#5e5244", "lid": "#3a2c22", "eye": "#a8701c", "whisker": "#2a221c", "padTip": "#c0a090", "ring": "#4a3a2c",
        "brow": "#a89882", "stripe": "#ece4d0"}
save_rig("galago", RIG, cols)
index("creatures/mammals/galago", "creatures/mammals/")   # (Frames reads only indexed species)
F = Frames("galago")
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
      ell("cranium", [0.033, 0.114, 0], [0.0215, 0.02, 0.0215], "@head", k=0.008, bone="head", hair=0.7, pat="agouti"),
      ell("cheek", [0.044, 0.105, 0.0105], [0.0125, 0.011, 0.0095], "@cheek", k=0.005, bone="head", mirror=True),
      ell("muzzle", [0.058, 0.1035, 0], [0.011, 0.0062, 0.0068], "@muzzle", k=0.0035, kc=0.0018, bone="head"),
      ell("nose", [0.0688, 0.1046, 0], [0.0026, 0.0024, 0.0034], "@nose", k=0.0012, kc=0.0006, bone="head", wet=0.3),
      ell("lip", [0.062, 0.099, 0], [0.006, 0.0024, 0.0052], "@pad", k=0.0016, kc=0.0008, bone="head"),
      ell("noseStripe", [0.056, 0.111, 0], [0.012, 0.0035, 0.0035], "@stripe", k=0.003, kc=0.0015, rot=[0, 0, -20], bone="head"),
      ell("brow", [0.047, 0.1245, 0], [0.007, 0.0035, 0.014], "@head", k=0.004, kc=0.002, bone="head"),
      whiskers([0.064, 0.102, 0.0045], [0.012, 0.02], "@whisker", rows=2, per=3, r=0.00012)]
E = [0.0505, 0.1155, 0.0112]
S += [paint("eyeRim", add(E, [-0.0008, 0, 0.0002]), [0.006, 0.0105, 0.0105], "@ring", 0.0016, bone="head", mirror=True)]
up = nrm([-0.2, 1, 0.55]); fc = nrm([0.85, 0.05, 0.55])
S += [ear_fin("ear", [0.026, 0.126, 0.0135], up, nrm(cross(up, fc)), 0.03, 0.0145, fc, "@ear", "@earIn", 0.0005, cup=0.5, tipness=0.85, root_half=0.6, n=19)]
# the ear's RIBS (it folds them): fine darker creases across the naked inner face
for i, g in enumerate((0.35, 0.55, 0.75)):
    c = [0.026 + up[0] * 0.03 * g + fc[0] * 0.003, 0.126 + up[1] * 0.03 * g, 0.0135 + up[2] * 0.03 * g + fc[2] * 0.003]
    S += [paint(f"earRib{i}", c, [0.0012, 0.0012, 0.009 * (1.1 - g * 0.5)], "@earRib", 0.0007, rot=[0, -35, 10], bone="head", mirror=True)]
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
      cone("tarsus", [fx, 0.004, fz], [fx + 0.026, 0.0034, fz], 0.0036, 0.003, "@foot", k=0.0016, kc=0.0008, bone="footHL", mirror=True)]
x0 = fx + 0.026
for j, (dz, L) in enumerate(((-0.0045, 0.009), (-0.0015, 0.0115), (0.0015, 0.0125), (0.0045, 0.0105))):
    a = [x0 - 0.001, 0.0028, fz + dz * 0.6]; b = [a[0] + L, 0.0018, fz + dz * 1.5]
    S += [cone(f"toe{j}", a, b, 0.0011, 0.0008, "@foot", k=0.0005, kc=0.0002, bone="footHL", mirror=True),
          ell(f"tpad{j}", add(b, [0.0008, 0, 0]), [0.002, 0.0012, 0.002], "@padTip", k=0.0004, kc=0.0002, bone="footHL", mirror=True)]
S += [cone("hallux", [x0 - 0.006, 0.003, fz - 0.003], [x0 + 0.001, 0.0018, fz - 0.0095], 0.0012, 0.0009, "@foot", k=0.0005, kc=0.0002, bone="footHL", mirror=True)]
S = [skr4(F.to_rest(s)) if s.get("type") in ("ell", "cone", "sphere", "horn", "tube") else s for s in S]
# ---- THE BUSHY TAIL (rest frame): longer than the body, hanging down behind then out along the ground, the end lifted;
#      thin at the root, fuller and darker toward its end -- tubes, one a tail bone, lumped (fleece) for the fur's tips
m = len(TAILP) - 2
M = [[(TAILP[i][0] + TAILP[i + 1][0]) / 2, (TAILP[i][1] + TAILP[i + 1][1]) / 2] for i in range(len(TAILP) - 1)]
def tpt(g):
    i = min(m - 1, int(g * m)); t = g * m - i
    A = TAILP[0] if i == 0 else M[i]; Bp = TAILP[-1] if i == m - 1 else M[i + 1]; C = TAILP[i + 1]
    return [(1 - t) ** 2 * A[j] + 2 * t * (1 - t) * C[j] + t * t * Bp[j] for j in range(2)]
def trad(g):
    return 0.0034 + 0.0062 * min(1.0, g / 0.6) ** 0.8 - 0.0085 * max(0.0, (g - 0.84) / 0.16) ** 1.8
S += bushy_path_tail(TAILP, tpt, trad, "@tail", n=7, fleece={"amp": 0.0016, "size": 0.003}, root=[-0.026, 0.04, 0, 0.0036])
S += [paint("tailEnd", list(tpt(0.82)) + [0], [0.05, 0.016, 0.016], "@tuft", 0.018, bone=f"tail{m - 1}")]
eyes = {"at": E, "from": [E[0] - 0.02, E[1] - 0.001, E[2] - 0.002], "r": 0.0086, "iris": "@eye", "pupil": "round", "lid": "@lid",
        "sink": 0.4, "socket": 1.02, "color": "#4a2a10"}
coats = [{"name": "Senegal"}, {"name": "Senegal"},
         {"name": "Mohol", "body": "#8e8a80", "head": "#8c887e", "tail": "#888476", "leg": "#bcb49a", "tuft": "#5e5a50"},
         {"name": "thick-tailed greater galago", "scale": 2.1, "body": "#7a6450", "head": "#786250", "cheek": "#8e7a64", "tail": "#6e5844",
          "tuft": "#3e3024", "leg": "#8a7058", "belly": "#b8a888", "stripe": "#b8a888"}]
about = ("THE SENEGAL GALAGO (lesser bushbaby, Galago senegalensis; 2026-12-21, code/tools/creaturegen/rework/living3/galago.py, on the tarsier's "
         "plan: a biped rig held half upright, written whole in its standing pose, sk.py Frames; scaled 1.2): ~15 cm head-body, the tail "
         "~25 cm. A small grey-buff lemur-kin sitting up on LONG HIND LEGS folded under it (a long foot, padded toes); BIG round forward "
         "EYES with dark rings and a PALE NOSE STRIPE between; a short pointed muzzle; BIG THIN NAKED BAT-LIKE EARS, ribbed where they "
         "fold; short arms with padded fingers; a LONG BUSHY TAIL, fuller and darker toward its end, hanging behind. Soft woolly "
         "grey-buff fur, pale yellowish beneath and on the legs. It leaps; nocturnal. Savanna and woodland of sub-Saharan Africa. "
         "Coats: Senegal, Mohol (greyer), thick-tailed greater galago (browner, 2.1x).")
finish("galago", copy.deepcopy(RIG), cols, S, eyes, about, coats=coats, shade={"back": 0.95, "belly": 1.08, "on": "@body"},
       mesh={"tris": [10000, 2600], "cell": 0.0011, "focus": {"head": 6, "earL": 3, "footHL": 3, "armL": 3}}, scx={"patScale": 0.05})
K = 1.2   # (written at the tarsier's size; a Senegal galago ~15 cm head-body)
P = os.path.join(slib.CG, "..", "..", "assets", "creatures", "mammals", "galago.json")
d = read(P); slib.dlib.scale_def(d, K)
d["tail"]["path"] = [[round(x * K, 4), round(y * K, 4)] for x, y in d["tail"]["path"]]
d["sculpt"]["mesh"]["cell"] = round(0.0011 * K, 5)
slib.dlib.save("mammals/galago", d)
index("creatures/mammals/galago", "creatures/mammals/")
check("creatures/mammals/galago")
if "--shot" in sys.argv: face("creatures/mammals/galago", "galago", 0.058, 0.14, 0.12, views="side,q", look=(0.3, 0.25, 1.8))
