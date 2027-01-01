# THE LESSER EGYPTIAN JERBOA (2026-11-21, rework/small/jerboa.py): a desert mouse built to hop -- NOT a little
# kangaroo. 10 cm head-body held half upright on two VERY long hind legs (the foot alone 5 cm, the three middle toes
# long, hair-cushioned beneath), the tiny forelegs held up under the chin; a MOUSE's head -- round, a short pointed
# muzzle with long whiskers -- with HUGE dark eyes and big, thin, rounded EARS; a TAIL near twice the body (18 cm),
# thin as a string, ending in a flat TUFT, black then white at the tip, carried out behind as a balance. Sandy buff
# above, pure white beneath and on the legs and feet; a pale hip stripe. It hops (the kangaroo's gait: both feet
# together). Coats: lesser Egyptian (sandy), the long-eared jerboa (greyer, the ears enormous), the great jerboa (bigger).
# Written in the STANDING pose and carried back onto each bone's rest frame (sc/prim/gen/sk.py, the kangaroo's way).
import sys, os, copy, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *
sys.path.insert(0, os.path.join(CG, "sc", "prim", "gen"))
from sk import Frames, r4 as skr4   # noqa: E402

PI = math.pi
TAILP = [[-0.034, 0.047], [-0.07, 0.03], [-0.12, 0.022], [-0.17, 0.028], [-0.215, 0.042]]
RIG = {
    "kind": "mammal", "headForm": False, "headTurn": 34, "graze": 0.3, "shy": 9, "print": "paw", "biped": True,
    "hop": {"period": 0.34, "h": 0.07, "sync": True},
    "rear": [-0.012, 0.05, 0, 0.03, 0.026, 0.024], "front": [0.022, 0.068, 0, 0.022, 0.02, 0.019],
    "neck": [0.03, 0.076, 0, 0.042, 0.086, 0, 0.013, 0.012],
    "head": [0.05, 0.092, 0, 0.016],
    "muzzle": [0.06, 0.09, 0, 0.074, 0.086, 0, 0.0085, 0.005], "nose": [0.078, 0.085, 0, 0.0025],
    "ears": [0.044, 0.104, 0.009, 0.036, 0.132, 0.017, 0.008, 0.003],
    "eyes": [0.06, 0.097, 0.011, 0.005],
    "legs": {"front": [0.03, 0.06, 0.01, 0.02], "hind": [-0.012, 0.044, 0.013, 0.015], "radii": [0.01, 0.0045, 0.0026],
             "foot": [0.026, 0.0026, 0.0042], "ankle": 0.0035, "kneeH": 1, "bend": [1, 1.4], "toe": 0.02, "thigh": 1.1},
    "tail": {"path": TAILP, "r1": 0.004, "r2": 0.002, "sway": 6, "speed": 0.5},
    "extras": [
        {"id": "armL", "parent": "body", "from": [0.03, 0.064, 0.009], "to": [0.04, 0.054, 0.009], "r1": 0.0035, "r2": 0.0025, "anim": {"axis": "z", "deg": 10, "speed": 0.9, "phase": 0.6, "amp": 1}},
        {"id": "armR", "parent": "body", "from": [0.03, 0.064, -0.009], "to": [0.04, 0.054, -0.009], "r1": 0.0035, "r2": 0.0025, "anim": {"axis": "z", "deg": 10, "speed": 0.9, "phase": 0.6, "amp": 1}},
    ],
    "gaits": {"walk": {"offsets": [0, 0, -1.88, -1.88], "stride": 0.018, "lift": 0.012, "bob": 0}, "run": {"offsets": [0, 0, -1.88, -1.88], "stride": 0.026, "lift": 0.018, "bob": 0}},
    # (2026-12-19 motion review: stride .05 / lift .035, run .07 / .05 were kangaroo-sized on a 4.4 cm hind leg -- the
    #  hind legs swung out flat behind and ahead, the body on its belly. Now about .4 / .27 of the hip height)
}
cols = {"body": "#c8a676", "belly": "#f4f0e8", "head": "#c6a474", "cheek": "#d2b48a", "muzzle": "#cfb088", "pad": "#ece0cc", "chin": "#f4f0e8",
        "nose": "#d8a09a", "ear": "#c0a07a", "earIn": "#e4bcb0", "leg": "#f2ede4", "foot": "#f0e8dc", "sole": "#d8ccba", "hand": "#ecd8cc",
        "tail": "#c4a274", "tuftB": "#1a1614", "tuftW": "#f4f0ea", "stripe": "#f2ece2", "lid": "#2a1c12", "eye": "#060404", "whisker": "#2a2420",
        "claw": "#d8cfc2", "tooth": "#e8c47a"}
save_rig("jerboa", RIG, cols)
F = Frames("jerboa")
S = []
B, Bl = "@body", "@belly"
# ---- the trunk (standing pose): a small pear tipped half upright, the haunch the heaviest of it, a white front
S += [ell("haunch", [-0.012, 0.046, 0], [0.028, 0.026, 0.024], B, k=0.01, rot=[0, 0, -25], bone="body"),
      ell("torso", [0.008, 0.059, 0], [0.019, 0.026, 0.019], B, k=0.01, rot=[0, 0, -45], bone="body"),
      ell("chest", [0.025, 0.072, 0], [0.016, 0.017, 0.016], B, k=0.008, rot=[0, 0, -40], bone="body"),
      ell("belly", [0.016, 0.052, 0], [0.012, 0.026, 0.016], Bl, k=0.007, kc=0.0035, rot=[0, 0, -42], bone="body"),
      ell("bib", [0.032, 0.068, 0], [0.008, 0.014, 0.012], Bl, k=0.005, kc=0.003, rot=[0, 0, -35], bone="body"),
      paint("hipStripe", [-0.012, 0.042, 0.022], [0.016, 0.004, 0.008], "@stripe", 0.0025, rot=[0, 0, 30], mirror=True)]
# ---- the neck and the MOUSE HEAD: round, a short pointed muzzle, huge eyes, big ears
S += [cone("neck", [0.026, 0.074, 0], [0.044, 0.088, 0], 0.0135, 0.0125, B, k=0.006, bone="neck"),
      ell("throat", [0.036, 0.077, 0], [0.01, 0.009, 0.01], Bl, k=0.004, kc=0.002, bone="neck"),
      ell("cranium", [0.05, 0.095, 0], [0.0175, 0.0155, 0.0155], "@head", k=0.006, bone="head"),
      ell("cheek", [0.058, 0.088, 0.0075], [0.011, 0.009, 0.007], "@cheek", k=0.004, bone="head", mirror=True),
      cone("snout", [0.058, 0.092, 0], [0.0765, 0.0855, 0], 0.0095, 0.0036, "@muzzle", k=0.003, kc=0.001, bone="head"),
      ell("bridge", [0.066, 0.0925, 0], [0.011, 0.0045, 0.006], "@head", k=0.002, kc=0.001, rot=[0, 0, -18], bone="head"),
      ell("whiskerPad", [0.072, 0.0845, 0.0032], [0.0048, 0.0036, 0.0034], "@pad", k=0.0012, kc=0.0005, bone="head", mirror=True),
      ell("noseTip", [0.0785, 0.0858, 0], [0.0018, 0.0016, 0.0021], "@nose", k=0.0007, kc=0.0003, bone="head", wet=0.25),
      ell("lip", [0.0735, 0.0812, 0], [0.003, 0.0018, 0.0034], "@pad", k=0.0006, kc=0.0003, bone="head"),
      ell("jaw", [0.064, 0.0815, 0], [0.008, 0.003, 0.0048], "@chin", k=0.0015, kc=0.0006, rot=[0, 0, 6], bone="head"),
      ell("tooth", [0.0752, 0.0806, 0.0006], [0.0005, 0.0016, 0.00045], "@tooth", k=0.0002, kc=0.0001, rot=[0, 0, -10], bone="head", mirror=True),
      whiskers([0.072, 0.0845, 0.0068], [0.03, 0.045], "@whisker", rows=4, per=4, r=0.00018)]
# the EARS: big thin rounded sheets, nearly naked, pink-buff in the hollow (fins: never in the field)
S += [ear_fin("ear", [0.044, 0.104, 0.0095], nrm([-0.28, 0.9, 0.32]), nrm(cross(nrm([-0.28, 0.9, 0.32]), nrm([0.65, 0.05, 0.76]))), 0.029, 0.0105,
              [0.65, 0.05, 0.76], "@ear", "@earIn", 0.0006, cup=0.55, tipness=0.92, root_half=0.75, n=17)]
# ---- the tiny ARMS held up under the chin, pink hands
S += [cone("uarm", [0.029, 0.066, 0.0085], [0.036, 0.059, 0.0095], 0.0036, 0.0026, B, k=0.002, bone="armL", mirror=True),
      cone("farm", [0.036, 0.059, 0.0095], [0.042, 0.055, 0.0085], 0.0026, 0.002, Bl, k=0.0015, bone="armL", mirror=True),
      ell("handF", [0.0445, 0.0545, 0.0082], [0.0028, 0.0022, 0.002], "@hand", k=0.001, bone="armL", mirror=True)]
# ---- the HIND LEGS, as the IK folds them standing: the thigh up in the haunch, a long thin shank back to the heel,
#      the FOOT longer still flat on the ground, three long middle toes, a cushion of stiff hair beneath
hp, kn, an = F.J("legHLu"), F.J("legHLl"), F.end("legHLl")
d = [kn[0] - hp[0], kn[1] - hp[1]]; th = math.degrees(math.atan2(d[0], -d[1]))
S += [ell("thigh", lerp(hp, kn, 0.45), [0.012, 0.017, 0.011], B, k=0.008, rot=[0, 0, th], bone="legHLu", mirror=True),
      cone("knee", lerp(hp, kn, 0.75), kn, 0.0085, 0.0045, "@leg", k=0.004, bone="legHLu", mirror=True),
      cone("shank", kn, add(an, [0, 0.001, 0]), 0.0042, 0.0026, "@leg", k=0.002, bone="legHLl", mirror=True)]
fx, fz = an[0], an[2]
S += [ell("heel", [fx - 0.001, 0.0045, fz], [0.0045, 0.0035, 0.0032], "@leg", k=0.002, kc=0.001, bone="footHL", mirror=True),
      cone("metatarsus", [fx, 0.004, fz], [fx + 0.032, 0.0032, fz], 0.0031, 0.0028, "@foot", k=0.0015, kc=0.0008, bone="footHL", mirror=True),
      ell("soleHair", [fx + 0.024, 0.0018, fz], [0.02, 0.0016, 0.0034], "@sole", k=0.001, kc=0.0005, bone="footHL", mirror=True)]
for j, dz in enumerate((-0.0028, 0.0, 0.0028)):
    a = [fx + 0.031, 0.003, fz + dz * 0.6]; b = [fx + 0.031 + (0.016 if j == 1 else 0.013), 0.0022, fz + dz * 1.4]
    S += [cone(f"toe{j}", a, b, 0.0016, 0.0013, "@foot", k=0.0008, kc=0.0004, bone="footHL", mirror=True),
          horn(f"claw{j}", [add(b, [-0.0008, 0.0002, 0]) + [0.0011], add(b, [0.0016, 0.0, 0]) + [0.0008], add(b, [0.0036, -0.0012, 0]) + [0.0]], "@claw", "footHL")]
S = [skr4(F.to_rest(s)) if s.get("type") in ("ell", "cone", "sphere", "horn", "tube") else s for s in S]
# ---- THE TAIL (rest frame): a string-thin sweep down the rig's path, the TUFT at its end -- flat, black then white
m = len(TAILP) - 2
M = [[(TAILP[i][0] + TAILP[i + 1][0]) / 2, (TAILP[i][1] + TAILP[i + 1][1]) / 2] for i in range(len(TAILP) - 1)]
def tpt(g):
    i = min(m - 1, int(g * m)); t = g * m - i
    A = TAILP[0] if i == 0 else M[i]; Bp = TAILP[-1] if i == m - 1 else M[i + 1]; C = TAILP[i + 1]
    return [(1 - t) ** 2 * A[j] + 2 * t * (1 - t) * C[j] + t * t * Bp[j] for j in range(2)]
def trad(g):
    r = 0.0036 * (1 - g) ** 1.5 + 0.0017
    return r + 0.0026 * max(0.0, (g - 0.74) / 0.26) ** 0.8 * (1 - 0.7 * max(0.0, (g - 0.93) / 0.07) ** 2)
pts = []
for i in range(29):
    g = i / 28; p = tpt(g); pts.append([p[0], p[1], 0, trad(g)])
pts.insert(0, [-0.022, 0.052, 0, 0.0048])
S += [{"id": "tail", "type": "sweep", "bones": ["tail", "tail1", "tail2"], "pts": pts, "k": 0.003, "kc": 0.0006, "color": "@tail",
       "aspect": 1.0, "bands": [[0.0, 0.62, "@tail"], [0.74, 0.88, "@tuftB"], [0.88, 1.0, "@tuftW"]], "bandEdge": 0.002, "end": "point"}]
# the tuft flattened into a feather (a flat vane either side of the string, black then white)
T0, T1, T2 = tpt(0.78), tpt(0.9), tpt(1.0)
S += [ell("tuftVane", [(T0[0] + T1[0]) / 2, (T0[1] + T1[1]) / 2 + 0.001, 0], [0.013, 0.0035, 0.0075], "@tuftB", k=0.002, kc=0.0008, bone="tail2", rot=[0, 0, 12]),
      ell("tuftTip", [(T1[0] + T2[0]) / 2 - 0.002, (T1[1] + T2[1]) / 2 + 0.001, 0], [0.011, 0.0032, 0.0065], "@tuftW", k=0.002, kc=0.0008, bone="tail2", rot=[0, 0, 18])]
eyes = {"at": [0.0605, 0.0985, 0.0118], "from": [0.05, 0.095, 0], "r": 0.0052, "iris": "@eye", "pupil": "round", "lid": "@lid", "sink": 0.48, "socket": 1.08}
coats = [{"name": "lesser Egyptian"}, {"name": "lesser Egyptian"},
         {"name": "long-eared", "body": "#a89a84", "head": "#a69882", "cheek": "#b8ac98", "muzzle": "#b4a892", "tail": "#a69882", "ear": "#b0a08c"},
         {"name": "great jerboa", "scale": 1.5, "body": "#b08c64", "head": "#ae8a62", "cheek": "#bc9a74", "muzzle": "#b89670", "tail": "#ac8a62"}]
variants = {"long-eared": {"colors": {"body": "#a89a84", "head": "#a69882", "cheek": "#b8ac98", "muzzle": "#b4a892", "tail": "#a69882", "ear": "#c4b4a4"},
                           "sculpt": {"shape": [ear_fin("ear", [0.044, 0.104, 0.0095], nrm([-0.3, 0.88, 0.36]), nrm(cross(nrm([-0.3, 0.88, 0.36]), nrm([0.65, 0.05, 0.76]))),
                                                        0.046, 0.016, [0.65, 0.05, 0.76], "@ear", "@earIn", 0.0007, cup=0.55, tipness=0.95, root_half=0.75, n=17)]}}}
about = ("a LESSER EGYPTIAN JERBOA (2026-11-21, code/tools/creaturegen/rework/small/jerboa.py, written in its standing pose, sk.py): a desert "
         "hopping mouse, not a kangaroo -- 10 cm held half upright on two very long hind legs (the foot alone 5 cm, three long "
         "middle toes, hair-cushioned beneath), the tiny forelegs held up under the chin; a mouse's round head with a short pointed "
         "muzzle and long whiskers, huge dark eyes, big thin rounded ears; an 18 cm string-thin tail ending in a flat tuft, black "
         "then white; sandy buff over pure white, a pale hip stripe. It hops, both feet together. Coats: lesser Egyptian, long-eared "
         "(greyer; the variant `long-eared` has the enormous ears), great jerboa (1.5x)")
R = copy.deepcopy(RIG); R["variants"] = variants
finish("jerboa", R, cols, S, eyes, about, coats=coats, shade={"back": 0.95, "belly": 1.08, "on": "@body"},
       mesh={"tris": [5600, 1500], "focus": {"head": 6, "earL": 3, "footHL": 2}})
if "--shot" in sys.argv: shot("jerboa")
