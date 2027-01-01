# VERREAUX'S SIFAKA (Propithecus verreauxi; 2026-12-21, rework/living3/sifaka.py): on the tarsier's / galago's plan
# (a BIPED rig held UPRIGHT -- the sifaka's own stance on the ground, where it hops sideways on its hind legs, the arms
# held up and out -- the sculpt written in the STANDING pose and carried back onto each bone's rest frame by
# sc/prim/gen/sk.py Frames), written at life size. What makes it a sifaka: a big lemur (45 cm head-body, the tail as long)
# standing nearly UPRIGHT on LONG strong hind legs (the thighs heavy, the feet long with a big grasping toe); short arms;
# a SMALL round head with a short BARE BLACK FACE (a dark muzzle, no snout like a ring-tail's), big amber-orange eyes,
# the small ears hidden in the fur; a DARK BROWN CROWN CAP; dense silky WHITE fur; a long white tail hanging down behind,
# its end curled on the ground. Coats: Verreaux's (white, brown cap), Coquerel's (white, MAROON chest, arms and thighs),
# crowned (white, the head dark).
import sys, os, copy, math, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from l3lib import check, index, face
import slib
from slib import ell, cone, paint, whiskers, add, lerp, nrm, save_rig, finish
sys.path.insert(0, os.path.join(slib.CG, "sc", "prim", "gen"))
from sk import Frames, r4 as skr4   # noqa: E402
from lemurlib import bushy_path_tail   # noqa: E402

N = "sifaka"
TAILP = [[-0.085, 0.25], [-0.13, 0.2], [-0.155, 0.13], [-0.165, 0.06], [-0.19, 0.025], [-0.26, 0.02], [-0.32, 0.04], [-0.33, 0.08]]
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 60, "graze": 0.2, "shy": 7, "print": "paw", "biped": True,
    "hop": {"period": 0.55, "h": 0.14, "sync": True},
    "rear": [-0.04, 0.28, 0, 0.1, 0.095, 0.085], "front": [0.0, 0.5, 0, 0.09, 0.1, 0.09],
    "neck": [0.01, 0.56, 0, 0.03, 0.61, 0, 0.042, 0.04],
    "head": [0.04, 0.655, 0, 0.05],
    "muzzle": [0.075, 0.64, 0, 0.1, 0.632, 0, 0.02, 0.014], "nose": [0.104, 0.634, 0, 0.007],
    "ears": [0.025, 0.69, 0.04, 0.02, 0.705, 0.05, 0.012, 0.003],
    "eyes": [0.076, 0.665, 0.022, 0.0115],
    "legs": {"front": [0.03, 0.46, 0.07, 0.11], "hind": [-0.04, 0.27, 0.06, 0.15], "radii": [0.04, 0.022, 0.016],
             "foot": [0.1, 0.014, 0.022], "ankle": 0.02, "kneeH": 1, "bend": [1, 1.18], "toe": 0.04, "thigh": 1.1},
    "tail": {"path": TAILP, "r1": 0.022, "r2": 0.012, "sway": 6, "speed": 0.4},
    "extras": [
        {"id": "armL", "parent": "body", "from": [0.015, 0.5, 0.075], "to": [0.07, 0.43, 0.1], "r1": 0.022, "r2": 0.017, "anim": {"axis": "z", "deg": 10, "speed": 0.6, "phase": 0.6, "amp": 1}},
        {"id": "armR", "parent": "body", "from": [0.015, 0.5, -0.075], "to": [0.07, 0.43, -0.1], "r1": 0.022, "r2": 0.017, "anim": {"axis": "z", "deg": 10, "speed": 0.6, "phase": 0.6, "amp": 1}},
    ],
    "gaits": {"walk": {"offsets": [0, 0, -1.88, -1.88], "stride": 0.1, "lift": 0.07, "bob": 0}, "run": {"offsets": [0, 0, -1.88, -1.88], "stride": 0.14, "lift": 0.1, "bob": 0}},
}
cols = {"body": "#ece8de", "belly": "#f4f0e6", "head": "#ece8de", "cap": "#5a3e2a", "inner": "#ece8de", "face": "#1e1a18", "muzzle": "#2a2420",
        "nose": "#141010", "ear": "#e4e0d6", "earIn": "#c8c0b4", "leg": "#ece8de", "foot": "#2a2420", "hand": "#2a2420", "tail": "#e8e4da",
        "lid": "#141010", "eye": "#d08a20", "whisker": "#1a1614", "nail": "#3a3230", "skin": "#3a3430"}
HY = -0.035   # (round 2: the neck short -- the head down onto the shoulders)
for k in ("head", "nose", "eyes", "ears"): RIG[k][1] += HY
for k in ("muzzle", "ears"): RIG[k][4] += HY
RIG["neck"][4] += HY
save_rig(N, RIG, cols)
index("creatures/mammals/" + N, "creatures/mammals/")   # (Frames reads only indexed species)
F = Frames(N)
S = []
B, I = "@body", "@inner"
fur = {"hair": 0.8, "pat": "agouti"}
# ---- the trunk, UPRIGHT: a heavy haunch on the long legs, a slim waist, a broad chest, the shoulders round
S += [ell("haunch", [-0.045, 0.285, 0], [0.085, 0.09, 0.08], B, k=0.04, rot=[0, 0, -70], bone="body", **fur),
      ell("waist", [-0.025, 0.38, 0], [0.065, 0.075, 0.07], B, k=0.04, rot=[0, 0, -82], bone="body", **fur),
      ell("chest", [-0.005, 0.47, 0], [0.07, 0.075, 0.085], I, k=0.04, rot=[0, 0, -80], bone="body", **fur),
      ell("back", [-0.045, 0.43, 0], [0.06, 0.12, 0.07], B, k=0.04, rot=[0, 0, -8], bone="body", **fur),
      ell("shoulder", [0.0, 0.515, 0], [0.05, 0.04, 0.09], B, k=0.03, bone="body", **fur)]
# ---- the neck and the SMALL ROUND HEAD: the dark crown cap, the short bare BLACK FACE, small furred ears
HS = []
HS += [cone("neck", [0.005, 0.54, 0], [0.03, 0.615, 0], 0.048, 0.044, B, k=0.022, bone="neck", **fur),
      ell("cranium", [0.035, 0.66, 0], [0.05, 0.047, 0.05], "@head", k=0.018, bone="head", **fur),
      ell("cap", [0.03, 0.682, 0], [0.042, 0.03, 0.044], "@cap", k=0.012, kc=0.006, rot=[0, 0, 10], bone="head", hair=0.6),
      ell("cheek", [0.052, 0.643, 0.026], [0.03, 0.03, 0.022], "@head", k=0.012, bone="head", mirror=True, **fur),
      ell("face", [0.07, 0.655, 0], [0.03, 0.036, 0.034], "@face", k=0.01, kc=0.005, bone="head"),
      ell("faceTop", [0.066, 0.672, 0], [0.024, 0.016, 0.03], "@face", k=0.008, kc=0.004, rot=[0, 0, 20], bone="head"),
      ell("muzzle", [0.093, 0.636, 0], [0.022, 0.016, 0.019], "@muzzle", k=0.008, kc=0.004, rot=[0, 0, -10], bone="head"),
      ell("nose", [0.112, 0.637, 0], [0.006, 0.007, 0.011], "@nose", k=0.003, kc=0.0015, bone="head", wet=0.3),
      ell("chin", [0.083, 0.621, 0], [0.016, 0.008, 0.014], "@muzzle", k=0.005, kc=0.003, bone="head"),
      paint("mouth", [0.1, 0.626, 0], [0.01, 0.0015, 0.012], "@nose", 0.002, bone="head"),
      whiskers([0.1, 0.634, 0.012], [0.02, 0.03], "@whisker", rows=2, per=3, r=0.0004)]
# the small ears, low on the sides of the head, half hidden in the fur: furred rounded nubs
HS += [ell("ear", [0.022, 0.676, 0.044], [0.014, 0.018, 0.008], "@ear", k=0.006, kc=0.003, rot=[0, -25, 10], bone="head", mirror=True, hair=0.6)]
HC = [0.035, 0.655, 0.0]; HK = 1.08
for sh in HS:   # (round 2) the head down HY and a little bigger
    if sh["id"] == "neck": sh["b"] = [0.03, 0.615 + HY, 0]; continue
    if sh["type"] == "whiskers": sh["at"] = [HC[0] + (sh["at"][0] - HC[0]) * HK, HC[1] + (sh["at"][1] - HC[1]) * HK + HY, sh["at"][2] * HK]; continue
    sh["c"] = [HC[0] + (sh["c"][0] - HC[0]) * HK, HC[1] + (sh["c"][1] - HC[1]) * HK + HY, sh["c"][2] * HK]
    sh["r"] = [v * HK for v in sh["r"]]
S += HS
# ---- the SHORT ARMS held up and forward, dark hands with long fingers
sh = [0.015, 0.5, 0.075]; el = [0.045, 0.44, 0.095]; wr = [0.085, 0.43, 0.095]
S += [cone("uarm", sh, el, 0.03, 0.024, I, k=0.016, bone="armL", mirror=True, **fur),
      cone("farm", el, wr, 0.024, 0.018, I, k=0.012, bone="armL", mirror=True, **fur),
      ell("palm", add(wr, [0.016, -0.004, 0]), [0.018, 0.012, 0.011], "@hand", k=0.005, bone="armL", mirror=True)]
for i in range(4):
    a = add(wr, [0.03, -0.004, (i - 1.5) * 0.006]); b = add(a, [0.016 + 0.004 * (1.5 - abs(i - 1.5)), -0.018, (i - 1.5) * 0.003])
    S += [cone(f"fing{i}", a, b, 0.0042, 0.0034, "@hand", k=0.002, kc=0.001, bone="armL", mirror=True)]
S += [cone("thumb", add(wr, [0.012, -0.006, -0.01]), add(wr, [0.03, -0.02, -0.016]), 0.0048, 0.0038, "@hand", k=0.002, kc=0.001, bone="armL", mirror=True)]
# ---- the LONG HIND LEGS as the IK folds them standing: heavy thighs, long shins, long dark feet, a big grasping toe
hp, kn, an = F.J("legHLu"), F.J("legHLl"), F.end("legHLl")
dd = [kn[0] - hp[0], kn[1] - hp[1]]; th = math.degrees(math.atan2(dd[0], -dd[1]))
S += [ell("thigh", lerp(hp, kn, 0.45), [0.055, 0.1, 0.05], I, k=0.03, rot=[0, 0, th], bone="legHLu", mirror=True, **fur),
      cone("knee", lerp(hp, kn, 0.8), kn, 0.038, 0.03, I, k=0.016, bone="legHLu", mirror=True, **fur),
      cone("shank", kn, add(an, [0, 0.008, 0]), 0.03, 0.02, B, k=0.012, bone="legHLl", mirror=True, **fur)]
fx, fz = an[0], an[2]
S += [ell("heel", [fx - 0.004, 0.02, fz], [0.02, 0.018, 0.017], "@foot", k=0.008, kc=0.004, bone="footHL", mirror=True),
      cone("sole", [fx, 0.016, fz], [fx + 0.085, 0.01, fz], 0.017, 0.013, "@foot", k=0.008, kc=0.004, bone="footHL", mirror=True)]
for j in range(4):
    z = fz - 0.006 + j * 0.0055
    S += [cone(f"toe{j}", [fx + 0.08, 0.009, z], [fx + 0.105 + 0.004 * (j == 1 or j == 2), 0.006, z + 0.002], 0.0048, 0.004, "@foot", k=0.002, kc=0.001, bone="footHL", mirror=True)]
S += [cone("hallux", [fx + 0.035, 0.012, fz - 0.014], [fx + 0.07, 0.008, fz - 0.03], 0.008, 0.006, "@foot", k=0.003, kc=0.0015, bone="footHL", mirror=True)]
S = [skr4(F.to_rest(s)) if s.get("type") in ("ell", "cone", "sphere", "horn", "tube") else s for s in S]
# ---- THE TAIL (rest frame): long and white, thick with fur, hanging behind, its end curled up off the ground
m = len(TAILP) - 2
M = [[(TAILP[i][0] + TAILP[i + 1][0]) / 2, (TAILP[i][1] + TAILP[i + 1][1]) / 2] for i in range(len(TAILP) - 1)]
def tpt(g):
    i = min(m - 1, int(g * m)); t = g * m - i
    A = TAILP[0] if i == 0 else M[i]; Bp = TAILP[-1] if i == m - 1 else M[i + 1]; C = TAILP[i + 1]
    return [(1 - t) ** 2 * A[j] + 2 * t * (1 - t) * C[j] + t * t * Bp[j] for j in range(2)]
def trad(g):
    return 0.024 - 0.006 * g - 0.012 * max(0.0, (g - 0.88) / 0.12) ** 1.5
S += bushy_path_tail(TAILP, tpt, trad, "@tail", n=6, fleece={"amp": 0.003, "size": 0.008}, root=[-0.06, 0.28, 0, 0.03], hair=0.6)
eyes = {"at": [0.035 + 0.0455 * 1.08, 0.655 + 0.012 * 1.08 + HY, 0.0215 * 1.08], "from": [0.05, 0.665 + HY, 0.008], "r": 0.0105, "iris": "@eye", "pupil": "round", "lid": "@lid",
        "sink": 0.5, "socket": 1.08}
coats = [{"name": "Verreaux's"}, {"name": "Verreaux's"},
         {"name": "Coquerel's", "inner": "#7a2a1e", "cap": "#e8e4da", "face": "#1a1614"},
         {"name": "crowned", "head": "#2a2420", "cap": "#2a2420", "inner": "#d8c8a8"}]
about = ("VERREAUX'S SIFAKA (Propithecus verreauxi; 2026-12-21, code/tools/creaturegen/rework/living3/sifaka.py, on the tarsier's and galago's "
         "plan: a biped rig held upright, written whole in its standing pose, sk.py Frames; life size): ~45 cm head-body, the tail as "
         "long, 3-3.5 kg. A big lemur standing nearly UPRIGHT on LONG strong hind legs (it hops sideways on them across open ground), the "
         "short arms held up and out; a small round head with a short BARE BLACK FACE and big amber eyes, the small ears hidden in the fur, "
         "a DARK BROWN CROWN CAP; dense silky WHITE fur; dark hands and long dark feet with a big grasping toe; a long white tail hanging "
         "behind, its end curled. Dry forests of south and south-west Madagascar. Coats: Verreaux's, Coquerel's (maroon chest, arms "
         "and thighs), crowned (the head dark).")
finish(N, copy.deepcopy(RIG), cols, S, eyes, about, coats=coats, shade={"back": 0.96, "belly": 1.04, "on": "@body"},
       mesh={"tris": [8000, 2200], "cell": 0.004, "focus": {"head": 6, "armL": 3, "footHL": 3}}, scx={"patScale": 0.2})
check("creatures/mammals/" + N)
if "--shot" in sys.argv: face("creatures/mammals/" + N, N, 0.07, 0.61, 0.32, views="side,q", look=(1.8, 0.25, 0.8))
