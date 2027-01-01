# skink.py (2026-11-21) -- writes assets/creatures/others/skink.json: the FIVE-LINED SKINK, Plestiodon fasciatus, 18 cm, the
# tail 60% of it. Run: python3 code/tools/creaturegen/rework/herps/skink.py (two passes: the body bare, probed, then the claws,
# the ear openings and the markings laid on it). The wall lizard's rig (herps/hlib.py rig), its own proportions.
# What makes it a skink: a smooth CYLINDRICAL body, low to the ground, with NO WAIST -- the neck as thick as the head and
# the trunk, the tail as thick again at its root; a conical head, the snout blunt-pointed; SHORT legs, small five-toed
# feet; SMOOTH GLOSSY overlapping scales (row scales, wet); FIVE PALE STRIPES on dark brown (the spine's, one each side
# high on the back, one low on each flank through the ear), the young's tail bright blue, the old male's jaws orange.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lizlib import *

SP = "others/skink"; OUT = SP + ".json"
Y0 = .0062
B = [-.004, Y0, 0]; C = [.020, Y0, 0]; N = [.040, Y0 + .0003, 0]; HD = [.046, Y0 + .0005, 0]
TX = [-.018, -.044, -.070, -.096]; TIP = -.122
RT = [(-.014, .0052), (-.022, .0050), (-.035, .0045), (-.05, .0039), (-.065, .0032), (-.08, .0025), (-.095, .0018), (-.108, .0012), (-.117, .0007), (TIP, .0003)]
YT = [(-.014, Y0), (-.03, .0052), (-.05, .0041)]
tr = lambda x: interp(RT, x)
ty = lambda x: interp(YT, x) if x >= -.05 else tr(x) + .0002
FS, FE, FW = [.033, .0062, .0042], [.031, .0050, .0092], [.035, .0010, .0108]
HH, HK, HA = [-.006, .0060, .0044], [-.002, .0054, .0098], [-.009, .0010, .0118]
HAND = nrm([math.cos(math.radians(25)), 0, math.sin(math.radians(25))])
FOOT = nrm([math.cos(math.radians(40)), 0, math.sin(math.radians(40))])
parts = rig(B, C, N, HD, TX, TIP, ty, tr, (FS, FE, FW, HH, HK, HA, (.0016, .0012, .0009), (.0019, .0014, .0010)),
            body_r=.0055, sw=10, speed=1.1, tail_deg=(10, 12, 14, 16), swing=26, lift=10, head_dir=(.016, -.001))
SH = Shapes(); S = SH.S
FR = {"pat": "rowscales", "frame": frame([0, Y0, 0], .009)}
HF = {"pat": "rowscales", "frame": frame([.05, Y0, 0], .006)}
W = .35
H = "head"
# ---- the head: a blunt cone, the crown flat, as wide at the back as the neck; big smooth head shields
S("headM", type="ell", bone=H, c=[.0505, .0066, 0], r=[.0110, .0042, .0050], k=.0012, color="@head", wet=W, **HF)
S("snout", type="ell", bone=H, c=[.0585, .0058, 0], r=[.0050, .0028, .0030], k=.0012, color="@head", wet=W, **HF)
S("jowl", type="ell", bone=H, c=[.0455, .0058, .0024], r=[.0055, .0036, .0030], k=.0014, color="@head", wet=W, mirror=True, **HF)
S("chin", type="ell", bone=H, c=[.0500, .0034, 0], r=[.0100, .0018, .0040], k=.0012, color="@chin", wet=W)
S("cutTop", type="box", bone=H, op="sub", c=[.052, .0122, 0], r=[.014, .0020, .008], rot=[0, 0, -12], k=.0005, color="@head")
S("brow", type="ell", bone=H, c=[.0525, .0085, .0024], r=[.0030, .0007, .0012], k=.0005, color="@head", wet=W, mirror=True)
# ---- the neck as thick as the head, the trunk a cylinder, the belly flat
S("neck", type="ell", bone="nape", c=[.039, Y0, 0], r=[.010, .0048, .0054], k=.002, color="@back", wet=W, **FR)
S("trunkF", type="ell", bone="chest", c=[.024, Y0, 0], r=[.017, .0054, .0060], k=.002, color="@back", wet=W, **FR)
S("trunkM", type="ell", c=[.006, Y0, 0], r=[.020, .0056, .0062], k=.002, color="@back", wet=W, **FR)
S("trunkR", type="ell", c=[-.010, Y0, 0], r=[.012, .0053, .0058], k=.002, color="@back", wet=W, **FR)
S("belly", type="ell", c=[.010, Y0 - .0022, 0], r=[.034, .0034, .0055], k=.0016, color="@belly", wet=W)
S("tailRoot", type="ell", c=[-.016, Y0 - .0002, 0], r=[.010, .0050, .0054], k=.002, color="@back", wet=W, **FR)
sweep_tail(S, -.014, TIP, ty, tr, "@back", k=.0015, n=22, pat="rowscales", r_frame=.006, end=None, wet=W,
           bands=[(-.03, TIP, "@tail")], bandEdge=.004)
# ---- short legs, small five-toed feet
limb_shapes(S, "legFLu", "legFLl", [.032, .0060, .0035], FE, FW, .0016, .0012, .0010, .0008, k=.0010, wet=W)
limb_shapes(S, "legHLu", "legHLl", [-.006, .0058, .0036], HK, HA, .0020, .0014, .0011, .0009, k=.0012, wet=W)
PALM = [FW[0] + HAND[0] * .001, .0009, FW[2] + HAND[2] * .001]
SOLE = [HA[0] + FOOT[0] * .0018, .0009, HA[2] + FOOT[2] * .0018]
S("palm", type="ell", bone="legFLl", c=PALM, r=[.0017, .0006, .0012], rot=[0, -25, 0], k=.0006, color="@limb", mirror=True)
S("sole", type="ell", bone="legHLl", c=SOLE, r=[.0028, .0006, .0014], rot=[0, -40, 0], k=.0006, color="@limb", mirror=True)
TOES = []
for i, (ang, m, L) in enumerate([(-55, .0010, .0018), (-26, .0013, .0027), (-2, .0015, .0033), (22, .0013, .0033), (52, .0010, .0020)]):
    TOES.append(digit(S, f"finger{i + 1}", "legFLl", add(PALM, roty(HAND, ang), m), roty(HAND, ang), L, .00030, .0009, .00028))
for i, (ang, m, L) in enumerate([(-38, .0020, .0026), (-20, .0024, .0038), (-6, .0027, .0050), (9, .0026, .0062), (58, .0012, .0034)]):
    TOES.append(digit(S, f"toe{i + 1}", "legHLl", add(SOLE, roty(FOOT, ang), m), roty(FOOT, ang), L, .00030, .0009, .00028))

EYE = {"at": [.0545, .0078, .0036], "from": [.0545, .0076, 0], "r": .0012, "color": "@eyeDark", "iris": "@eye", "pupil": "round", "lid": "@head", "sink": .55, "socket": 1.15}
COLORS = {"back": "#4a3424", "head": "#5a3e26", "chin": "#d8c8a8", "belly": "#cbbd9e", "limb": "#4e3a28", "toe": "#5a4430", "tail": "#4e3826",
          "stripe": "#d8c89a", "lip": "#e0d4b0", "claw": "#2a2018", "mouth": "#2a1e16", "ear": "#1e1610", "eye": "#3a2414", "eyeDark": "#0e0806", "jaw": "#5a3e26"}
JUV = {"back": "#1a1612", "head": "#1e1a14", "limb": "#221c16", "toe": "#2a221a", "tail": "#2a5ad0", "stripe": "#f0e2a0", "lip": "#f0e2a0"}
MALE = {"back": "#7a5a3c", "head": "#c05a28", "jaw": "#e0702c", "limb": "#7a5a3c", "tail": "#7a5e44", "stripe": "#a48a62", "lip": "#e08a40", "chin": "#e8a060"}
d = {"name": "skink",
     "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/herps/skink.py): the FIVE-LINED SKINK, Plestiodon fasciatus, 18 cm, the "
               "tail 60% of it. A smooth CYLINDRICAL body low to the ground with no waist -- the neck as thick as the head, the tail as "
               "thick again at its root, tapering long; a conical head with a flat crown and a blunt-pointed snout, small eyes with lids, the "
               "ear opening behind the jaw; SHORT legs, small five-toed clawed feet; SMOOTH GLOSSY overlapping scales (`rowscales`, wet). "
               "FIVE PALE STRIPES on dark brown (paints): down the spine, high on each side, and low on each flank through the ear, "
               "running onto the tail. Coats: adult (brown, cream stripes), juvenile (black, bright stripes, a BLUE TAIL), old male (the "
               "stripes faded, the head and jaws orange). A quick sinuous scurry, the tail swinging.",
     "kind": "parts",
     "flags": {"print": "none", "legLen": .006, "shy": 3},
     "colors": COLORS,
     "params": {"stripes": True},
     "coats": [{"name": "adult"}, {"name": "juvenile", "colors": JUV}, {"name": "old male", "colors": MALE}],
     "variants": {"juvenile": {"scale": .5, "colors": JUV}, "old male": {"scale": 1.1, "colors": MALE}},
     "parts": parts,
     "sculpt": {"keep": [], "paint": .2, "patScale": .45,
                "mesh": {"cell": .00035, "tris": [9000, 2600], "anchor": 0, "symmetric": True, "focus": {"head": 3, "legFLl": 2, "legHLl": 2}},
                "shape": SH, "eyes": EYE}}

def bone_at(x):
    if x > .046: return "head"
    if x > .040: return "nape"
    if x > .020: return "chest"
    if x > TX[0]: return "body"
    return "caud" + str(1 + sum(1 for t in TX[1:] if x < t))
def axis(x):
    if x > .044: return [x, .0062, 0]
    if x > -.014: return [x, Y0, 0]
    return [x, ty(x), 0]

def markings():
    M = Marks(SP, SH, axis=axis)
    # the five stripes: rays from the axis at fixed angles, every 2 mm from the snout back onto the tail
    for nm, phi, x0, x1, w in (("mid", 0, .058, -.07, .0011), ("dl", 38, .056, -.08, .0011), ("lat", 82, .050, -.03, .0010)):
        for sg in ((1,) if phi == 0 else (1, -1)):
            xs = [x0 - (x0 - x1) * i / 60 for i in range(61)]
            groups = {}
            for x in xs: groups.setdefault(bone_at(x), []).append(x)
            for b, g in groups.items():
                g = sorted(set(g + [g[0] + .0021, g[-1] - .0021]), reverse=True)
                M.stroke(f"st{nm}{'L' if sg > 0 else 'R'}{b}", [(axis(x), ring_dir(phi, sg)) for x in g], w, "@stripe", b, when="stripes")
    # the lips' pale scales
    for sg in (1, -1):
        M.stroke("lip" + ("L" if sg > 0 else "R"), [([x, .0045, 0], [0, -.1, sg]) for x in (.062, .059, .055, .051, .047, .043)], .0010, "@lip", "head")
    out = M.lay(.05)
    e = rays_hits(SP, SH, [[[.0425, .0062, 0], [.0425, .0062, .02]]])[0]
    out.append({"id": "ear", "type": "ell", "bone": "head", "op": "sub", "c": [e[0], e[1], e[2] + .0002], "r": [.0006, .0008, .0006], "k": .0002, "color": "@ear", "mirror": True})
    return out

if __name__ == "__main__":
    dump(OUT, d)
    SH += claws(SP, SH, TOES, .0009, .0001, bend=.2) + markings()
    dump(OUT, d)
    views("skink", [-.125, 0, -.02], [.065, .015, .02], [.050, .0065, 0], .012)
    print(len(SH), "shapes")
