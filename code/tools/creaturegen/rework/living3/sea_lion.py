# THE SEA LION (California sea lion, Zalophus californianus; 2026-12-20, rework/living3/sea_lion.py), written whole on
# its own "parts" rig (the seal's bones: body -> neck -> head, body -> hips -> tail, the four flippers; and a wrist in
# each fore-flipper, the blade on it) in its LAND pose. What makes it an eared seal and not the harbour seal
# (sea/seal.json, which lies on its belly and humps along):
#  - it STANDS UP on its long fore-flippers, the chest raised high, a long supple neck held up, the head level;
#  - the HIND FLIPPERS turned FORWARD under the pelvis, flat on the ground, so it walks on all four;
#  - the FORE-FLIPPERS LONG (a quarter of its length), naked, dark and leathery, blades splayed out on the ground;
#  - small rolled EXTERNAL EAR FLAPS behind the eye (a true seal has a hole);
#  - a longer, narrower, dog-like MUZZLE, a flat forehead (the bull: a high domed sagittal CREST), long pale whiskers;
#  - a sleek brown coat, darker when wet, the flippers black-brown.
# 1.8 m nose to hind-flipper tips (a cow); the bull coat x1.3, darker, crested. Built with the cetacean helpers
# (sc/sea3/gen/cetlib.py: Rig, the flipper fin sheets), imported. Ground at y = 0.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "sc", "sea3", "gen")))
from l3lib import check, shot, index, face
from cetlib import Rig, S, flipper_sheet, norm, add, sub, mul, cross, dot, write_to

R = Rig()
W = {}
def bone(id, parent, world, r=0.03, anim=None):
    W[id] = world
    rel = [world[i] - (W[parent][i] if parent else 0) for i in range(3)]
    R.add(id, parent, rel, shape={"shape": "sphere", "size": {"r": r}}, color="@back", anim=anim)
bone("body", None, [0.0, 0.32, 0.0], 0.15)
bone("neck", "body", [0.22, 0.56, 0.0], 0.1, anim={"axis": "y", "deg": 6, "speed": 0.25, "phase": 0})
bone("head", "neck", [0.34, 0.83, 0.0], 0.08, anim={"axis": "z", "deg": 5, "speed": 0.4, "phase": 1.3})
bone("hips", "body", [-0.32, 0.2, 0.0], 0.12)
bone("tail", "hips", [-0.56, 0.13, 0.0], 0.04)
for side, s in (("L", 1), ("R", -1)):
    bone(f"fflip{side}", "body", [0.17, 0.4, s * 0.12])
    # (2026-12-21) the WRIST: where the furred arm ends and the naked blade begins, so the blade can be laid flat on the
    # sand pointing back and out when it sprawls (haulout.js poseRestSL), or held off the surface swimming
    bone(f"fwrist{side}", f"fflip{side}", [0.237, 0.08, s * 0.187])
    bone(f"hflip{side}", "hips", [-0.44, 0.1, s * 0.08])

B, F = "@back", "@flip"
def tube(id, bone_, pts, k, color=B, **kw): return S("tube", id=id, bone=bone_, pts=[list(p) for p in pts], k=k, color=color, **kw)
def ell(id, bone_, c, r, k, color=B, **kw): return S("ell", id=id, bone=bone_, c=c, r=r, k=k, color=color, **kw)
def cone(id, bone_, a, b, ra, rb, k, color=B, **kw): return S("cone", id=id, bone=bone_, a=a, b=b, ra=ra, rb=rb, k=k, color=color, **kw)

sh = []
# THE BODY: one sinuous line from the tail stub low behind, up over the back to the raised chest and the long neck
sh += [tube("trunkT", "tail", [(-0.67, 0.115, 0, 0.03), (-0.61, 0.125, 0, 0.052), (-0.53, 0.15, 0, 0.085)], 0.03),
       tube("trunkP", "hips", [(-0.57, 0.14, 0, 0.07), (-0.47, 0.17, 0, 0.108), (-0.37, 0.2, 0, 0.132), (-0.25, 0.24, 0, 0.148)], 0.05),
       tube("trunkB", None, [(-0.31, 0.22, 0, 0.145), (-0.16, 0.285, 0, 0.16), (-0.01, 0.355, 0, 0.165), (0.1, 0.425, 0, 0.16), (0.18, 0.49, 0, 0.148)], 0.06),
       tube("trunkN", "neck", [(0.15, 0.47, 0, 0.15), (0.22, 0.57, 0, 0.128), (0.27, 0.67, 0, 0.108), (0.31, 0.76, 0, 0.094), (0.34, 0.83, 0, 0.088)], 0.05),
       ell("belly", None, [-0.17, 0.18, 0], [0.24, 0.07, 0.125], 0.06, "@belly"),
       ell("keel", None, [0.14, 0.36, 0], [0.1, 0.11, 0.115], 0.06, "@belly"),
       ell("nape", "neck", [0.24, 0.66, 0], [0.07, 0.1, 0.09], 0.05)]
# THE HEAD: a domed cranium, a flat forehead running into a LONG narrow muzzle; the bull's crest gated by its coat
sh += [ell("cranium", "head", [0.36, 0.865, 0], [0.092, 0.078, 0.076], 0.035),
       ell("muzzle", "head", [0.465, 0.838, 0], [0.085, 0.043, 0.042], 0.03),
       ell("bridge", "head", [0.43, 0.868, 0], [0.07, 0.028, 0.034], 0.025),
       ell("chin", "head", [0.44, 0.8, 0], [0.065, 0.028, 0.036], 0.022, "@belly"),
       ell("pad", "head", [0.505, 0.826, 0.022], [0.042, 0.027, 0.021], 0.014, "@muzzle", mirror=True),
       ell("nosepad", "head", [0.548, 0.845, 0], [0.011, 0.015, 0.019], 0.008, "@nosepad"),
       S("tube", id="nostril", bone="head", pts=[[0.556, 0.856, 0.01, 0.0035], [0.559, 0.842, 0.005, 0.003]], k=0.002, color="@nose", op="sub", mirror=True),
       S("tube", id="mouth", bone="head", pts=[[0.553, 0.818, 0.0, 0.003], [0.535, 0.814, 0.02, 0.003], [0.49, 0.812, 0.034, 0.0028], [0.44, 0.818, 0.04, 0.0025]],
         k=0.003, color="@nose", op="sub", mirror=True),
       {"when": "crest", "v": ell("crest", "head", [0.345, 0.925, 0], [0.085, 0.045, 0.045], 0.04, "@crest")}]
# the EAR FLAPS: small, rolled, pointing back and a little down, behind the eye
sh += [cone("ear", "head", [0.334, 0.888, 0.066], [0.286, 0.87, 0.083], 0.011, 0.0042, 0.004, "@ear", mirror=True),
       ell("earBase", "head", [0.335, 0.886, 0.062], [0.012, 0.012, 0.01], 0.006, mirror=True)]
# the WHISKERS: long, pale, fanned out and back from the pads
i = 0
for row, (y, n) in enumerate([(0.836, 3), (0.826, 4), (0.815, 4), (0.805, 3)]):
    for j in range(n):
        x = 0.528 - 0.013 * j - 0.004 * row
        a = [x, y, 0.035 + 0.004 * j]
        dv = norm([-0.3 - 0.12 * j, -0.1 - 0.06 * row + 0.08, 1.0]); L = 0.11 + 0.025 * math.sin(i * 1.7) - 0.01 * row
        sh.append(cone(f"wh{i}", "head", a, add(a, mul(dv, L)), 0.0009, 0.0003, 0, "@whisker", mirror=True)); i += 1

# THE FORE-FLIPPERS: the arm furred down out of the shoulder to the wrist at the ground, then the long naked blade
# splayed forward and out flat on the ground, broad at the wrist and tapering to a rounded tip
sh += [ell("shoulder", "fflipL", [0.16, 0.36, 0.11], [0.08, 0.12, 0.065], 0.05, mirror=True),
       cone("forearm", "fflipL", [0.18, 0.31, 0.135], [0.235, 0.075, 0.185], 0.06, 0.044, 0.035, mirror=True),
       cone("wrist", "fwristL", [0.235, 0.085, 0.185], [0.25, 0.03, 0.2], 0.042, 0.03, 0.02, F, mirror=True)]
fsd = norm([0.62, -0.02, 0.78]); fcd = norm([0.78, 0.0, -0.62])
sh += [flipper_sheet("ffin", "fwristL", [0.255, 0.022, 0.205], fsd, fcd, 0.4,
                     lambda t: 0.15 - 0.07 * t ** 1.2 - 0.04 * max(0.0, (t - 0.85) / 0.15) ** 2, 0.032, F,
                     le_off=lambda t: 0.035 * math.sin(math.pi * t) * 0.5, sink=0.05, mirror=True,
                     droop=lambda t: -0.012 * math.sin(math.pi * t * 0.8))]
# (2026-12-30: the wrist WIDENS into the blade, a web down to each edge of its root -- a round stump stood on a paddle)
WEB = [add([0.258, 0.026, 0.21], mul(fcd, d)) for d in (-0.02, -0.125)]   # (the blade lies behind its leading edge, which leaves from the wrist)
sh += [cone(f"web{j}", "fwristL", [0.222, 0.135, 0.172], p, 0.04, 0.016, 0.035, F, mirror=True) for j, p in enumerate(WEB)]
sh += [cone("instep", "fwristL", [0.235, 0.075, 0.185], add(add([0.255, 0.022, 0.205], mul(fsd, 0.15)), mul(fcd, -0.07)), 0.036, 0.012, 0.04, F, mirror=True)]
# THE HIND FLIPPERS: turned FORWARD under the pelvis -- from the ankle a broad flat fan on the ground pointing forward
# and out, wide across the toes, three small nails on the top
sh += [cone("shank", "hflipL", [-0.42, 0.16, 0.06], [-0.45, 0.05, 0.095], 0.06, 0.038, 0.04, mirror=True),
       ell("heel", "hflipL", [-0.46, 0.04, 0.1], [0.05, 0.03, 0.04], 0.02, F, mirror=True)]
hsd = norm([0.55, -0.01, 0.84]); hcd = norm([0.84, 0.0, -0.55])
sh += [flipper_sheet("hfin", "hflipL", [-0.455, 0.018, 0.105], hsd, hcd, 0.3,
                     lambda t: 0.085 + 0.08 * t ** 0.9 - 0.02 * max(0.0, (t - 0.9) / 0.1), 0.026, F,
                     le_off=lambda t: 0.04 * t, sink=0.05, mirror=True)]
for j in range(3):
    t = 0.62; p = add(add([-0.455, 0.018, 0.105], mul(hsd, 0.3 * t)), mul(hcd, 0.06 * t - 0.03 - 0.03 * j))
    sh.append(ell(f"nail{j}", "hflipL", add(p, [0, 0.012, 0]), [0.008, 0.004, 0.006], 0.002, "@claw", mirror=True))

for p in sh:
    q = p.get("v", p)
    if q.get("op") != "sub" and not q.get("id", "").startswith("wh"): q["wet"] = 0.18

d = {
    "name": "sea-lion",
    "_about": ("THE SEA LION, California sea lion Zalophus californianus (2026-12-20, code/tools/creaturegen/rework/living3/sea_lion.py, "
               "written whole on its own parts rig, the seal's bones): 1.8 m nose to hind-flipper tips (a cow), drawn in its LAND "
               "pose -- standing up on its LONG naked fore-flippers splayed flat on the ground, the chest raised, a long supple neck "
               "held up, the head level; the HIND FLIPPERS turned FORWARD under the pelvis, flat on the ground, so it walks on all "
               "four (a true seal cannot). Small rolled EXTERNAL EAR FLAPS behind the eye; a long narrow dog-like muzzle, a flat "
               "forehead, long pale whiskers; sleek brown, the flippers black-brown. Coats: cow (brown), cow dry (golden tan), "
               "BULL (x1.3, dark chocolate, the high domed sagittal crest). Pacific coasts of North America (Baja California to "
               "British Columbia); its kin (Steller, South American, Australian, NZ sea lions) round the Pacific and the south."),
    "kind": "parts",
    "facet": False,
    "params": {"crest": False},
    "colors": {"back": "#5c4230", "belly": "#6a4e38", "flip": "#2a2018", "muzzle": "#5a4232", "nose": "#141010", "nosepad": "#221a16",
               "claw": "#1e1812", "whisker": "#e4dccc", "ear": "#4e382a", "crest": "#6a5a4a"},
    "coats": [
        {"name": "cow, wet"}, {"name": "cow, wet"},
        {"name": "cow, dry", "back": "#a07a52", "belly": "#ae8a62", "muzzle": "#9a7650", "ear": "#8a6846", "flip": "#3a2c20"},
        {"name": "bull", "back": "#3a2a20", "belly": "#44322a", "muzzle": "#3e2e24", "ear": "#32241c", "crest": "#7a6a58", "scale": 1.3,
         "params": {"crest": True}},
    ],
    "parts": R.parts,
    "sculpt": {
        "keep": [],
        "mottle": {"amount": 0},
        "mesh": {"cell": 0.0065, "tris": [10000, 3000], "focus": {"head": 4}, "far": 14},
        "shape": sh,
        "eyes": {"at": [0.415, 0.878, 0.058], "from": [0.36, 0.872, 0], "r": 0.019, "color": "#050505", "iris": "#140d08", "pupil": "round",
                 "lid": "#2a1e16", "sink": 0.45, "socket": 1.08, "bone": "head"},
    },
}
write_to("sea/sea-lion", d)
index("creatures/sea/sea-lion", "creatures/sea/")
check("creatures/sea/sea-lion")
if "--shot" in sys.argv:
    shot("creatures/sea/sea-lion", "sea-lion", sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
if "--face" in sys.argv: face("creatures/sea/sea-lion", "sea-lion", 0.44, 0.85, 0.35, views="front")
