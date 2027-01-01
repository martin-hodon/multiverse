# tuatara.py (2026-12-19) -- writes assets/creatures/others/tuatara.json: the TUATARA, Sphenodon punctatus, a male 55 cm,
# the last of the rhynchocephalians (New Zealand; not a lizard). Run: python3 code/tools/creaturegen/rework/herps2/tuatara.py
# (two passes: the body bare, probed, then the crests, the claws, the mouth, the lateral fold and the speckles laid on it).
# The wall lizard's rig (herps/hlib.py rig) at the tuatara's build.
# What makes it a tuatara (not a lizard, not an iguana): a BIG HEAD, deep and broad behind (the jaw muscles), the snout
# blunt and short, the upper jaw's tip a down-hanging BEAK over the lower; big dark eyes; NO ear opening; the CREST -- a
# row of soft, widely spaced, triangular white spines from the nape down the back (taller on the male), a gap at the hips
# and a lower serrated row down the tail; a stout trunk on strong sprawled legs, short toes with claws; a fold of skin
# along the flank; a thick tail no longer than the body; olive to grey-brown, finely speckled pale, a paler belly.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h2lib import *

SP = "others/tuatara"; OUT = SP + ".json"
Y0 = .046
B = [-.050, Y0, 0]; C = [.060, Y0 + .002, 0]; N = [.105, Y0 + .008, 0]; HD = [.128, Y0 + .012, 0]
TX = [-.080, -.150, -.220, -.290]; TIP = -.355
RT = [(-.07, .030), (-.10, .026), (-.15, .021), (-.20, .016), (-.25, .011), (-.30, .007), (-.33, .004), (TIP, .0012)]
tr = lambda x: interp(RT, x)
ty = lambda x: interp([(-.07, Y0 - .002), (-.15, Y0 - .010), (-.25, .026), (TIP, .012)], x)
FS, FE, FW = [.078, .042, .026], [.072, .030, .060], [.088, .006, .072]
HH, HK, HA = [-.058, .042, .030], [-.040, .036, .076], [-.072, .006, .084]
HAND = nrm([math.cos(math.radians(20)), 0, math.sin(math.radians(20))])
FOOT = nrm([math.cos(math.radians(32)), 0, math.sin(math.radians(32))])
parts = rig(B, C, N, HD, TX, TIP, ty, tr, (FS, FE, FW, HH, HK, HA, (.011, .009, .007), (.014, .010, .008)),
            body_r=.032, sw=7, speed=.5, tail_deg=(9, 11, 13, 15), swing=24, lift=12, head_dir=(.04, -.004))
SH = Shapes(); S = SH.S
FR = {"pat": "scales", "frame": frame([0, Y0, 0], .03)}
HF = {"pat": "scales", "frame": frame([.17, .06, 0], .02)}
H = "head"
# ---- the head: big; deep and broad behind (the jaw muscles), the crown flat, the snout short and blunt, the upper jaw's
# tip a little BEAK hanging over the lower; a brow ridge; no ear opening
S("headM", type="ell", bone=H, c=[.150, .064, 0], r=[.030, .027, .026], k=.006, color="@head", **HF)
S("jowl", type="ell", bone=H, c=[.140, .056, .016], r=[.024, .022, .014], rot=[0, -8, 0], k=.006, color="@head", mirror=True, **HF)
S("midHead", type="ell", bone=H, c=[.172, .063, 0], r=[.024, .021, .019], k=.006, color="@head", **HF)
S("snout", type="ell", bone=H, c=[.192, .059, 0], r=[.016, .0150, .0115], rot=[0, 0, -8], k=.005, color="@head", **HF)
S("beak", type="ell", bone=H, c=[.2055, .0515, 0], r=[.0055, .0105, .0075], rot=[0, 0, -14], k=.003, color="@head", **HF)
S("chin", type="ell", bone=H, c=[.163, .043, 0], r=[.036, .0085, .0175], k=.005, color="@chin", **HF)
S("brow", type="ell", bone=H, c=[.170, .0790, .0150], r=[.016, .0055, .0078], rot=[0, 8, -6], k=.003, color="@head", mirror=True, **HF)
S("cutTop", type="box", bone=H, op="sub", c=[.165, .099, 0], r=[.07, .012, .05], rot=[0, 0, -5], k=.004, color="@head")
# ---- the neck: narrowing behind the jaws, then thickening into the shoulders; a skin fold (gular) under the throat
S("neck", type="tube", bone="nape", pts=[[.085, Y0 + .006, 0, .030], [.106, Y0 + .011, 0, .025], [.124, .060, 0, .0215], [.134, .062, 0, .023]], k=.008, color="@back", **FR)
S("throat", type="ell", bone="nape", c=[.118, .041, 0], r=[.024, .011, .017], k=.007, color="@chin")
S("gular", type="ell", bone="nape", c=[.112, .037, 0], r=[.005, .005, .017], k=.004, color="@chin")
# ---- the trunk: stout, deep; the belly flat and paler; shoulders and hips; the flank fold
S("trunkF", type="ell", bone="chest", c=[.058, Y0 + .002, 0], r=[.055, .030, .036], k=.012, color="@back", **FR)
S("trunkM", type="ell", c=[-.002, Y0, 0], r=[.060, .032, .040], k=.012, color="@back", **FR)
S("trunkR", type="ell", c=[-.050, Y0 - .002, 0], r=[.035, .029, .034], k=.012, color="@back", **FR)
S("belly", type="ell", c=[.005, Y0 - .018, 0], r=[.095, .014, .034], k=.010, color="@belly")
S("shoulders", type="ell", bone="chest", c=[.078, Y0, .020], r=[.022, .022, .016], k=.010, color="@back", mirror=True, **FR)
S("pelvis", type="ell", c=[-.058, Y0 - .002, .020], r=[.024, .022, .016], k=.010, color="@back", mirror=True, **FR)
S("fold", type="tube", pts=[[.060, Y0 - .006, .033, .0035], [.010, Y0 - .008, .039, .0040], [-.035, Y0 - .007, .035, .0035]], k=.004, color="@back", mirror=True, **FR)
# ---- the tail: thick, a little flattened side to side, no longer than the body
S("tailRoot", type="ell", c=[-.080, Y0 - .004, 0], r=[.030, .028, .027], k=.010, color="@back", **FR)
pts = []
n = 20
for t in range(n + 1):
    x = -.07 + (TIP + .07) * (1 - (1 - t / n) ** 1.3)
    pts.append([round(x, 6), round(ty(x), 6), 0, round(tr(x), 6), 1.15])
S("tail", type="sweep", bones=["caud1", "caud2", "caud3", "caud4"], pts=pts, k=.008, color="@back", end="point", pat="scales", frame=frame([-.07, Y0, 0], .025, (-1, 0, 0)))
# ---- the legs: strong, sprawled; short thick fingers and toes, claws
limb_shapes(S, "legFLu", "legFLl", [.076, .042, .020], FE, FW, .012, .0095, .0085, .0072, k=.006, **FR)
limb_shapes(S, "legHLu", "legHLl", [-.058, .042, .022], HK, HA, .015, .011, .0095, .0078, k=.007, **FR)
S("thigh", type="ell", bone="legHLu", c=lerp([-.058, .042, .028], HK, .45), r=[.022, .015, .020], rot=[0, -20, 0], k=.006, color="@limb", mirror=True, **FR)
S("forearmM", type="ell", bone="legFLl", c=lerp(FE, FW, .35), r=[.010, .012, .010], k=.004, color="@limb", mirror=True, **FR)
PALM = [FW[0] + HAND[0] * .006, .0055, FW[2] + HAND[2] * .006]
SOLE = [HA[0] + FOOT[0] * .009, .0055, HA[2] + FOOT[2] * .009]
S("palm", type="ell", bone="legFLl", c=PALM, r=[.011, .0048, .010], rot=[0, -20, 0], k=.003, color="@limb", mirror=True, **FR)
S("sole", type="ell", bone="legHLl", c=SOLE, r=[.015, .0050, .012], rot=[0, -32, 0], k=.003, color="@limb", mirror=True, **FR)
TOES = []
for i, (ang, L) in enumerate([(-55, .008), (-25, .012), (0, .014), (25, .013), (52, .009)]):
    dd = roty(HAND, ang); TOES.append(digit(S, f"finger{i + 1}", "legFLl", add(PALM, dd, .006), dd, L, .0032, .0055, .0032, col="@limb"))
for i, (ang, L) in enumerate([(-45, .010), (-20, .015), (2, .018), (24, .019), (52, .012)]):
    dd = roty(FOOT, ang); TOES.append(digit(S, f"toe{i + 1}", "legHLl", add(SOLE, dd, .008), dd, L, .0034, .0055, .0032, col="@limb"))

EYE = {"at": [.1705, .0725, .0200], "from": [.169, .069, 0], "r": .0052, "color": "@eyeDark", "iris": "@eye", "pupil": "slit", "lid": "@head", "sink": .68, "socket": 1.4}
COLORS = {"back": "#5d6340", "head": "#61663f", "chin": "#7e8256", "belly": "#a6a272", "limb": "#596038", "crest": "#d8cc98", "crestTip": "#e8dfb8",
          "speck": "#c8c48c", "dark": "#3a3e28", "claw": "#2a2820", "mouth": "#2c2a1e", "eye": "#6a4c28", "eyeDark": "#140e08"}
GREY = {"back": "#6a685c", "head": "#6c6a5e", "limb": "#646256", "chin": "#a09c8a", "belly": "#aca690", "speck": "#cac4ac", "dark": "#44423a", "crest": "#d4ccb0"}
RED = {"back": "#7a5a40", "head": "#7c5c42", "limb": "#72543c", "chin": "#a88c6a", "belly": "#b49a74", "speck": "#d6c296", "dark": "#4e3a2a", "crest": "#dccca0"}
d = {"name": "tuatara",
     "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/herps2/tuatara.py): the TUATARA, Sphenodon punctatus, a male 55 cm, "
               "the last rhynchocephalian (New Zealand) -- not a lizard. A BIG HEAD, deep and broad behind (the jaw muscles), the "
               "crown flat, the snout short and blunt, the upper jaw's tip a little BEAK hanging over the lower; big dark eyes "
               "under a brow ridge; NO ear opening; the CREST: soft, widely spaced, triangular pale spines (a serrated `fin` a "
               "bone) from the nape down the back, taller on the male, a gap over the hips, a lower serrated row down the tail; "
               "a stout trunk with a skin fold along the flank, strong sprawled legs, short toes with claws (`horn`s); a thick "
               "tail no longer than the body, a little flattened. Olive-green, finely speckled pale (dabs), darker blotches, a "
               "paler belly, granular scales. Coats: olive male, grey, reddish-brown; the female's crest low (`when: female`).",
     "kind": "parts",
     "flags": {"print": "none", "legLen": .038, "shy": 1.5},
     "colors": COLORS,
     "params": {"male": True, "female": False},
     "coats": [{"name": "olive"}, {"name": "olive"}, {"name": "grey", "colors": GREY}, {"name": "reddish-brown", "colors": RED},
               {"name": "female", "scale": .85, "params": {"male": False, "female": True}}],
     "variants": {"male": {}, "female": {"scale": .85, "params": {"male": False, "female": True}}, "grey": {"colors": GREY}, "reddish-brown": {"colors": RED},
                  "young": {"scale": .2, "params": {"male": False, "female": True}, "colors": {"back": "#7a7a52", "speck": "#e0dca8"}}},
     "parts": parts,
     "sculpt": {"keep": [], "paint": .25, "patScale": .35,
                "mesh": {"cell": .0016, "tris": [15000, 3400], "anchor": 0, "symmetric": True, "focus": {"head": 2.5, "legFLl": 1.6, "legHLl": 1.6}},
                "shape": SH, "eyes": EYE}}

def bone_at(x):
    if x > .128: return "head"
    if x > .105: return "nape"
    if x > .060: return "chest"
    if x > TX[0]: return "body"
    return "caud" + str(1 + sum(1 for t in TX[1:] if x < t))
def axis(x):
    if x > .128: return [x, .060, 0]
    if x > .085: return [x, interp([(.085, Y0 + .006), (.128, .059)], x), 0]
    if x > -.07: return [x, Y0, 0]
    return [x, ty(x), 0]

def serrated(id_, bone, XF, XR, hs, top, sink, thick, notch=.12, lean=.35, when=None, col="@crest"):
    """a crest: spines (heights hs, front to back between XF and XR) as one serrated sheet on the midline, the notches
    between low (the spines stand apart), each tip leaning back (rework/herps' iguana's, the notches deeper)"""
    xs = [XF + (XR - XF) * i / (len(hs) - 1) for i in range(len(hs))]
    gap = (XF - XR) / max(1, len(hs) - 1)
    root = [[x, top(x) - sink, 0] for x in [XR - .4 * gap + (XF - XR + .8 * gap) * k / 10 for k in range(11)]]
    edge = [[XR - .4 * gap, top(XR - .4 * gap) + .05 * hs[-1], 0, 1.0]]; corners = []
    tips = [[x - lean * h, top(x - lean * h) + h, 0] for x, h in zip(xs, hs)]
    rev = list(reversed(tips)); rh = list(reversed(hs))
    for k, tp in enumerate(rev):
        if k:
            a = rev[k - 1]; xm = (a[0] + tp[0]) / 2 + lean * min(rh[k - 1], rh[k]) * .5
            if notch > 0:
                corners.append(len(edge)); edge.append([xm, top(xm) + notch * min(rh[k - 1], rh[k]), 0, 1.0])
            else:   # (the spines apart: the rim runs down to the skin and along it between them)
                for xx in (xm - gap * .22, xm + gap * .22):
                    corners.append(len(edge)); edge.append([xx, top(xx) + .0004, 0, 1.0])
        corners.append(len(edge)); edge.append(tp[:3] + [1.0])
    edge.append([XF + .4 * gap, top(XF + .4 * gap) + .05 * hs[0], 0, 1.0])
    q = {"id": id_, "type": "fin", "bone": bone, "root": root, "edge": edge, "corners": corners, "thick": thick, "slope": .35,
         "fair": {"r": thick * 1.2, "rows": 3}, "color": col, "tip": "@crestTip", "n": max(60, 9 * len(hs)), "across": 4}
    if when: q = {"when": when, **q}
    return q

def crests():
    T = back_table(SP, SH, [round(.150 - .0025 * k, 4) for k in range(200)], .02, .2)
    top = lambda x: interp(T, x)
    ramp = lambda a, b, n: [a + (b - a) * i / (n - 1) for i in range(n)]
    out = []
    for sex, f in (("male", 1.0), ("female", .45)):
        out += [serrated(f"crN{sex[0]}", "nape", .128, .090, [x * f for x in ramp(.0075, .0095, 9)], top, .0025, .0012, notch=.15, lean=.3, when=sex),
                serrated(f"crC{sex[0]}", "chest", .085, .040, [x * f for x in ramp(.0080, .0060, 10)], top, .0025, .0012, notch=.15, lean=.3, when=sex),
                serrated(f"crB{sex[0]}", "body", .035, -.042, [x * f for x in ramp(.0055, .0032, 16)], top, .0022, .0011, notch=.15, lean=.3, when=sex)]
    out += [serrated("crT1", "caud1", -.090, -.145, ramp(.0050, .0045, 8), top, .002, .0014, notch=.3, col="@dark"),
            serrated("crT2", "caud2", -.152, -.215, ramp(.0042, .0032, 9), top, .002, .0012, notch=.3, col="@dark"),
            serrated("crT3", "caud3", -.222, -.282, ramp(.0030, .0018, 8), top, .0015, .0010, notch=.3, col="@dark")]
    return out

def details():
    out = []
    xs = [.205, .200, .194, .186, .176, .166, .156, .146, .138, .132]
    ys = [.0435, .0440, .0445, .0450, .0455, .0462, .0470, .0480, .0492, .0505]
    hits = rays_hits(SP, SH, [[[x, y, 0], [x, y, .1]] for x, y in zip(xs, ys)])
    P_ = [h for h in hits if h]
    for _ in range(2):
        P_ = [P_[0]] + [[(P_[i - 1][k] + 2 * P_[i][k] + P_[i + 1][k]) / 4 for k in range(3)] for i in range(1, len(P_) - 1)] + [P_[-1]]
    out.append({"id": "mouth", "type": "tube", "bone": H, "op": "paint", "pts": [h + [.0011] for h in P_], "kc": .0004, "color": "@mouth", "mirror": True})
    nos = rays_hits(SP, SH, [[[.195, .060, .004], [.25, .066, .012]]])[0]
    if nos: out.append({"id": "naris", "type": "ell", "bone": H, "op": "sub", "c": nos, "r": [.0022, .0016, .0014], "k": .0006, "color": "@mouth", "mirror": True})
    return out

def markings():
    M = Marks(SP, SH, axis=axis); rng = random.Random(21)
    # fine pale speckles all over the back and flanks, the head and the tail
    for j in range(560):
        x = rng.uniform(-.30, .19); phi = rng.uniform(-115, 115)
        s = .0007 * rng.uniform(.6, 1.3) * (1 if x > -.08 else (tr(x) / .03) ** .5 + .2)
        M.spot(f"sp{j}", axis(x), ring_dir(abs(phi), 1 if phi >= 0 else -1), s, s * rng.uniform(.7, 1), "@speck", bone_at(x), r=.03)
    # a few darker blotches on the back and the tail
    for j in range(26):
        x = rng.uniform(-.28, .09); phi = rng.uniform(-80, 80)
        s = .006 * rng.uniform(.7, 1.3) * (1 if x > -.08 else (tr(x) / .03) ** .5)
        M.spot(f"bl{j}", axis(x), ring_dir(abs(phi), 1 if phi >= 0 else -1), s, s * .8, "@dark", bone_at(x), r=.03)
    return M.lay(.15)

if __name__ == "__main__":
    dump(OUT, d)
    listed(SP)
    SH += crests() + details() + claws(SP, SH, TOES, .007, .0005, bend=.25, col="@claw") + markings()
    dump(OUT, d)
    views("tuatara", [-.36, 0, -.1], [.21, .09, .1], [.165, .060, 0], .035)
    print(len(SH), "shapes")
