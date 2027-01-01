# THE BLACK-TAILED PRAIRIE DOG (Cynomys ludovicianus; 2026-12-21, rework/living3/prairie_dog.py), SITTING UP on its
# haunches as it watches over its town -- built on the jerboa's and the tarsier's plan (small/jerboa.py, living3/
# tarsier.py): a biped rig held upright, the sculpt written in the STANDING pose and carried back onto each bone's rest
# frame (sc/prim/gen/sk.py Frames). What makes it a prairie dog and not a marmot or a ground squirrel: a STOUT, PLUMP
# ground squirrel (35 cm, a kilo) sitting bolt UPRIGHT, the body a pear on its fat haunches, the short forepaws held
# together against the chest; a round blunt head, small dark eyes in a pale ring, SMALL ears pressed close to the head;
# a SHORT flat tail (8 cm) lying out behind, its last third BLACK; even tan-buff fur grizzled with dark hairs, the belly
# and chin pale cream; short dark claws. Coats: tan, sandy (paler), rufous; the white-tailed prairie dog (C. leucurus:
# a white tail tip, a dark cheek patch).
import sys, os, copy, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from l3lib import check, index, face
import slib
from slib import ell, cone, paint, horn, ear_fin, whiskers, add, sub, lerp, nrm, cross, save_rig, finish
sys.path.insert(0, os.path.join(slib.CG, "sc", "prim", "gen"))
from sk import Frames, r4 as skr4   # noqa: E402

TAILP = [[-0.085, 0.05], [-0.11, 0.03], [-0.14, 0.022], [-0.175, 0.024]]
RIG = {
    "kind": "mammal", "headForm": "rodent", "headTurn": 60, "graze": 0.5, "shy": 6, "print": "paw", "biped": True,
    "rear": [-0.025, 0.08, 0, 0.07, 0.07, 0.068], "front": [0.015, 0.2, 0, 0.05, 0.052, 0.05],
    "neck": [0.025, 0.225, 0, 0.042, 0.258, 0, 0.038, 0.036],
    "head": [0.05, 0.278, 0, 0.04],
    "muzzle": [0.082, 0.27, 0, 0.098, 0.266, 0, 0.018, 0.014], "nose": [0.106, 0.272, 0, 0.006],
    "ears": [0.03, 0.3, 0.033, 0.026, 0.31, 0.041, 0.01, 0.004],
    "eyes": [0.076, 0.29, 0.026, 0.0078],
    "legs": {"front": [0.05, 0.17, 0.028, 0.03], "hind": [-0.02, 0.09, 0.045, 0.06], "radii": [0.034, 0.016, 0.01],
             "foot": [0.03, 0.006, 0.012], "ankle": 0.009, "kneeH": 1, "bend": [1, 1.45], "toe": 0.02, "thigh": 1.2},
    "tail": {"path": TAILP, "r1": 0.011, "r2": 0.008, "sway": 8, "speed": 0.6},
    "extras": [
        {"id": "armL", "parent": "body", "from": [0.05, 0.2, 0.034], "to": [0.072, 0.168, 0.032], "r1": 0.011, "r2": 0.009, "anim": {"axis": "z", "deg": 8, "speed": 0.7, "phase": 0.6, "amp": 1}},
        {"id": "armR", "parent": "body", "from": [0.05, 0.2, -0.034], "to": [0.072, 0.168, -0.032], "r1": 0.011, "r2": 0.009, "anim": {"axis": "z", "deg": 8, "speed": 0.7, "phase": 0.6, "amp": 1}},
    ],
    "gaits": {"walk": {"offsets": [0, 0, -1.88, -1.88], "stride": 0.04, "lift": 0.02, "bob": 0}, "run": {"offsets": [0, 0, -1.88, -1.88], "stride": 0.06, "lift": 0.03, "bob": 0}},
}
cols = {"body": "#b08c66", "belly": "#e2d0ae", "head": "#ae8a64", "cheek": "#bc9a74", "muzzle": "#c4a47e", "pad": "#d4bc98", "chin": "#e6d6b6",
        "nose": "#3a2c26", "ear": "#a07e5a", "earIn": "#8a6a4c", "leg": "#a8865f", "foot": "#a4845e", "hand": "#a4845e", "tail": "#a8865e",
        "tip": "#1c1612", "lid": "#2a1c14", "eye": "#060404", "whisker": "#1e1814", "claw": "#2a2018", "ring": "#dcc8a4", "tooth": "#e2b464"}
save_rig("prairie-dog", RIG, cols)
index("creatures/mammals/prairie-dog", "creatures/mammals/")
F = Frames("prairie-dog")
S = []
B, Bl = "@body", "@belly"
A = dict(hair=0.6, pat="agouti")
# ---- the trunk, SITTING UP: a pear on its fat haunches, near upright (leaning ~18 deg forward), the belly cream
S += [ell("haunch", [-0.028, 0.074, 0], [0.078, 0.07, 0.075], B, k=0.03, rot=[0, 0, -10], bone="body", **A),
      ell("torso", [-0.006, 0.145, 0], [0.062, 0.082, 0.065], B, k=0.03, rot=[0, 0, -16], bone="body", **A),
      ell("chest", [0.016, 0.2, 0], [0.047, 0.05, 0.05], B, k=0.022, rot=[0, 0, -14], bone="body", **A),
      ell("belly", [0.03, 0.125, 0], [0.032, 0.075, 0.046], Bl, k=0.018, kc=0.008, rot=[0, 0, -16], bone="body"),
      ell("bib", [0.04, 0.2, 0], [0.018, 0.035, 0.034], Bl, k=0.012, kc=0.006, rot=[0, 0, -12], bone="body")]
# ---- the neck and the ROUND BLUNT HEAD: small eyes in a pale ring, small ears close to the head
S += [cone("neck", [0.022, 0.215, 0], [0.04, 0.258, 0], 0.04, 0.036, B, k=0.016, bone="neck", **A),
      ell("throat", [0.04, 0.236, 0], [0.024, 0.02, 0.028], Bl, k=0.01, kc=0.005, bone="neck"),
      ell("cranium", [0.048, 0.282, 0], [0.042, 0.035, 0.038], "@head", k=0.014, bone="head", **A),
      ell("cheek", [0.066, 0.268, 0.02], [0.026, 0.022, 0.02], "@cheek", k=0.01, bone="head", mirror=True),
      ell("muzzle", [0.09, 0.268, 0], [0.018, 0.016, 0.019], "@muzzle", k=0.008, kc=0.004, bone="head"),
      ell("bridge", [0.078, 0.282, 0], [0.024, 0.012, 0.018], "@head", k=0.008, kc=0.004, rot=[0, 0, -12], bone="head"),
      ell("whiskerPad", [0.098, 0.264, 0.007], [0.009, 0.008, 0.008], "@pad", k=0.003, kc=0.0015, bone="head", mirror=True),
      ell("nose", [0.1065, 0.2715, 0], [0.004, 0.0038, 0.0065], "@nose", k=0.0015, kc=0.0007, bone="head", wet=0.25),
      ell("lip", [0.1, 0.256, 0], [0.007, 0.004, 0.008], "@pad", k=0.0015, kc=0.0007, bone="head"),
      ell("jaw", [0.086, 0.253, 0], [0.016, 0.007, 0.014], "@chin", k=0.004, kc=0.002, rot=[0, 0, 8], bone="head"),
      ell("tooth", [0.1015, 0.2545, 0.0013], [0.0012, 0.0035, 0.0011], "@tooth", k=0.0004, kc=0.0002, rot=[0, 0, -8], bone="head", mirror=True),
      whiskers([0.1, 0.265, 0.012], [0.03, 0.045], "@whisker", rows=3, per=3, r=0.0003)]
E = [0.076, 0.29, 0.026]
S += [paint("eyeRing", add(E, [-0.001, 0, -0.001]), [0.008, 0.0118, 0.011], "@ring", 0.0025, bone="head", mirror=True)]
up = nrm([-0.35, 0.9, 0.3]); fc = nrm([0.55, 0.05, 0.83])
S += [ear_fin("ear", [0.029, 0.298, 0.033], up, nrm(cross(up, fc)), 0.012, 0.0125, fc, "@ear", "@earIn", 0.0018, cup=0.4, tipness=0.7, root_half=0.8, n=13)]
# ---- the short FOREPAWS held together against the chest, dark claws
S += [cone("uarm", [0.047, 0.198, 0.033], [0.07, 0.17, 0.031], 0.014, 0.01, B, k=0.006, bone="armL", mirror=True, **A),
      cone("farm", [0.07, 0.17, 0.031], [0.084, 0.153, 0.02], 0.01, 0.0075, "@leg", k=0.004, bone="armL", mirror=True),
      ell("handF", [0.087, 0.149, 0.016], [0.009, 0.0075, 0.0075], "@hand", k=0.003, bone="armL", mirror=True)]
for i, dz in enumerate((-0.004, 0.0, 0.004)):
    a = [0.093, 0.145, 0.016 + dz]
    S += [horn(f"fclaw{i}", [add(a, [-0.001, 0.001, 0]) + [0.0014], add(a, [0.002, -0.0015, 0]) + [0.001], add(a, [0.0035, -0.005, 0]) + [0.0]], "@claw", "armL")]
# ---- the HIND LEGS folded under the haunch: a fat thigh, a short shank to the heel, the foot flat forward, dark claws
hp, kn, an = F.J("legHLu"), F.J("legHLl"), F.end("legHLl")
dd = [kn[0] - hp[0], kn[1] - hp[1]]; th = math.degrees(math.atan2(dd[0], -dd[1]))
S += [ell("thigh", add(lerp(hp, kn, 0.5), [0, 0, 0.006]), [0.03, 0.044, 0.026], B, k=0.016, rot=[0, 0, th], bone="legHLu", mirror=True, **A),
      cone("shank", kn, add(an, [0, 0.002, 0]), 0.016, 0.01, "@leg", k=0.006, bone="legHLl", mirror=True)]
fx, fz = an[0], an[2]
S += [ell("heel", [fx, 0.009, fz], [0.012, 0.009, 0.011], "@leg", k=0.005, kc=0.002, bone="footHL", mirror=True),
      ell("hfoot", [fx + 0.024, 0.0075, fz + 0.002], [0.034, 0.0085, 0.014], "@foot", k=0.004, kc=0.002, bone="footHL", mirror=True)]
for j, dz in enumerate((-0.007, -0.0025, 0.0025, 0.007)):
    a = [fx + 0.056, 0.006, fz + 0.002 + dz]
    S += [horn(f"hclaw{j}", [add(a, [-0.002, 0, 0]) + [0.0018], add(a, [0.003, -0.001, 0]) + [0.0012], add(a, [0.007, -0.004, 0]) + [0.0]], "@claw", "footHL")]
S = [skr4(F.to_rest(s)) if s.get("type") in ("ell", "cone", "sphere", "horn", "tube") else s for s in S]
# ---- THE TAIL (rest frame): short and flat-ish, lying out behind, its last third black
m = len(TAILP) - 2
M = [[(TAILP[i][0] + TAILP[i + 1][0]) / 2, (TAILP[i][1] + TAILP[i + 1][1]) / 2] for i in range(len(TAILP) - 1)]
def tpt(g):
    i = min(m - 1, int(g * m)); t = g * m - i
    A0 = TAILP[0] if i == 0 else M[i]; Bp = TAILP[-1] if i == m - 1 else M[i + 1]; C = TAILP[i + 1]
    return [(1 - t) ** 2 * A0[j] + 2 * t * (1 - t) * C[j] + t * t * Bp[j] for j in range(2)]
pts = [[-0.07, 0.062, 0, 0.016]] + [[*tpt(i / 16), 0, 0.0115 - 0.004 * (i / 16) ** 2] + [0.6] for i in range(17)]
S += [{"id": "tail", "type": "sweep", "bones": ["tail"] + [f"tail{i}" for i in range(1, m)], "pts": slib.r4(pts), "k": 0.006, "kc": 0.002,
       "color": "@tail", "hair": 1, "bands": [[0.0, 0.6, "@tail"], [0.68, 1.0, "@tip"]], "bandEdge": 0.008, "end": "round"}]
eyes = {"at": E, "from": [E[0] - 0.026, E[1] - 0.004, E[2] * 0.2], "r": 0.0078, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.56, "socket": 1.08}
coats = [{"name": "tan"}, {"name": "tan"},
         {"name": "sandy", "body": "#c4a47e", "head": "#c2a27c", "cheek": "#ccae88", "leg": "#bc9c76", "tail": "#bc9c74"},
         {"name": "rufous", "body": "#a87a52", "head": "#a67850", "cheek": "#b48862", "leg": "#a07450", "tail": "#a07650"},
         {"name": "white-tailed", "body": "#b4966e", "head": "#b0926a", "tip": "#ece4d4", "cheek": "#5a4632"}]
about = ("THE BLACK-TAILED PRAIRIE DOG (Cynomys ludovicianus; 2026-12-21, code/tools/creaturegen/rework/living3/prairie_dog.py, written in its "
         "SITTING-UP pose on the jerboa's and tarsier's biped plan, sk.py Frames): a stout plump ground squirrel, 35 cm and a kilo, "
         "sitting bolt upright on its fat haunches as a sentry, the short forepaws held against the chest; a round blunt head, small "
         "dark eyes in a pale ring, small ears pressed close; a short flat 8 cm tail lying out behind, its last third black; even "
         "tan-buff fur grizzled darker, the belly and chin cream; short dark claws. A colony burrower of the North American Great "
         "Plains. Coats: tan, sandy, rufous, white-tailed (C. leucurus: the tail tipped white)")
finish("prairie-dog", copy.deepcopy(RIG), cols, S, eyes, about, coats=coats, shade={"back": 0.92, "belly": 1.08, "on": "@body"},
       mesh={"tris": [6000, 1600], "focus": {"head": 6, "footHL": 2, "armL": 2}}, scx={"patScale": 0.12})
check("creatures/mammals/prairie-dog")
if "--shot" in sys.argv: face("creatures/mammals/prairie-dog", "prairie-dog", 0.08, 0.27, 0.22, views="side,q", look=(1.6, 0.3, 0.9))
