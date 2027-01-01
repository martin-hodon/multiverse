# axolotl.py (2026-12-19) -- writes assets/creatures/others/axolotl.json: the AXOLOTL, Ambystoma mexicanum, 23 cm, a
# salamander that never leaves the water nor its larval shape. Run: python3 code/tools/creaturegen/rework/herps2/axolotl.py
# (two passes: the body bare, probed, then the dorsal fin, the mouth, the grooves and the marks laid on it).
# The wall lizard's rig (herps/hlib.py rig) at a salamander's build, the fire salamander's scale (herps/salamander.py).
# What makes it an axolotl: a WIDE FLAT HEAD, broader than the body, rounded in front, the mouth a wide line round the
# snout turned up at its corners (the "smile"); SMALL lidless eyes set wide on the sides of the head's top; behind the head
# THREE FEATHERY EXTERNAL GILLS a side, branched stalks fanned back and up, each fringed with filaments (two serrated
# `fin` sheets a stalk), the stalks and fringes of blood-red/pink; a soft round trunk with costal grooves; short thin legs,
# four slender fingers, five toes; a long FINNED TAIL, flattened side to side into a tall paddle (a sweep of elliptic
# section) whose fin runs forward low along the back to the shoulders. Wet skin. Coats: leucistic (pink-white, dark eyes,
# red gills), wild (dark olive speckled black with gold flecks, purple-grey gills), golden albino, melanoid.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h2lib import *

SP = "others/axolotl"; OUT = SP + ".json"
Y0 = .0135
B = [-.020, Y0, 0]; C = [.014, Y0, 0]; N = [.046, Y0, 0]; HD = [.056, Y0 + .001, 0]
TX = [-.036, -.062, -.088, -.110]; TIP = -.138
RT = [(-.030, .0062), (-.040, .0052), (-.060, .0040), (-.085, .0030), (-.105, .0021), (-.122, .0012), (-.133, .0005), (TIP, .0001)]
AS = [(-.030, 1.45), (-.045, 2.4), (-.065, 3.3), (-.090, 3.7), (-.115, 3.4), (-.130, 2.6), (TIP, 2.0)]
tr = lambda x: interp(RT, x)
ty = lambda x: interp([(-.030, Y0), (-.060, Y0 + .0015), (-.100, Y0 + .0015), (TIP, Y0 + .0005)], x)
FS, FE, FW = [.034, .0115, .0075], [.033, .0090, .0165], [.039, .0022, .0200]
HH, HK, HA = [-.031, .0112, .0078], [-.028, .0092, .0185], [-.035, .0022, .0225]
HAND = nrm([math.cos(math.radians(20)), 0, math.sin(math.radians(20))])
FOOT = nrm([math.cos(math.radians(30)), 0, math.sin(math.radians(30))])
parts = rig(B, C, N, HD, TX, TIP, ty, tr, (FS, FE, FW, HH, HK, HA, (.0026, .0020, .0016), (.0030, .0022, .0017)),
            body_r=.0095, sw=10, speed=.6, tail_deg=(14, 17, 20, 23), swing=26, lift=10, head_dir=(.025, 0))
SH = Shapes(); S = SH.S
W = {"wet": .55}
H = "head"
# ---- the head: WIDE and FLAT, broader than the trunk, the front a broad rounded arc; the chin flat
S("headM", type="ell", bone=H, c=[.069, .0170, 0], r=[.0185, .0068, .0205], k=.0030, color="@head", **W)
S("snout", type="ell", bone=H, c=[.080, .0158, 0], r=[.0105, .0058, .0160], k=.0030, color="@head", **W)
S("crown", type="ell", bone=H, c=[.071, .0205, 0], r=[.0140, .0040, .0115], k=.0028, color="@head", **W)
S("gillShelf", type="ell", bone=H, c=[.0595, .0165, .0110], r=[.0085, .0062, .0072], rot=[0, 20, 0], k=.0030, color="@head", mirror=True, **W)
S("chin", type="ell", bone=H, c=[.068, .0118, 0], r=[.0190, .0042, .0160], k=.0028, color="@belly", **W)
S("cutChin", type="box", bone=H, op="sub", c=[.068, .0035, 0], r=[.03, .0045, .03], k=.0015, color="@belly")
# ---- the neck (the gular fold under it), the trunk: soft, round, a little flattened; the belly pale
S("neck", type="ell", bone="nape", c=[.049, Y0 + .0005, 0], r=[.011, .0074, .0112], k=.0030, color="@back", **W)
S("throat", type="ell", bone="nape", c=[.052, .0100, 0], r=[.010, .0040, .0100], k=.0025, color="@belly", **W)
S("trunkF", type="ell", bone="chest", c=[.026, Y0, 0], r=[.022, .0080, .0110], k=.0035, color="@back", **W)
S("trunkM", type="ell", c=[.000, Y0, 0], r=[.030, .0082, .0116], k=.0035, color="@back", **W)
S("trunkR", type="ell", c=[-.024, Y0, 0], r=[.016, .0076, .0092], k=.0035, color="@back", **W)
S("belly", type="ell", c=[.002, Y0 - .0030, 0], r=[.040, .0050, .0096], k=.0030, color="@belly", **W)
S("pelvis", type="ell", c=[-.030, Y0 - .0002, .0050], r=[.0070, .0060, .0045], k=.0025, color="@back", mirror=True, **W)
S("vent", type="ell", c=[-.036, Y0 - .0050, 0], r=[.0050, .0026, .0030], k=.0020, color="@belly", **W)
# ---- the tail: a tall paddle, flattened side to side (its fin the ellipse's thin top and bottom)
pts = []
n = 22
for t in range(n + 1):
    x = -.028 + (TIP + .028) * (1 - (1 - t / n) ** 1.25)
    pts.append([round(x, 6), round(ty(x), 6), 0, round(tr(x), 6), round(interp(AS, x), 3)])
S("tail", type="sweep", bones=["caud1", "caud2", "caud3", "caud4"], pts=pts, k=.0030, color="@back", end="point", **W)
# ---- the legs: short and thin; four slender fingers, five toes, round tips
limb_shapes(S, "legFLu", "legFLl", [.033, .0115, .0060], FE, FW, .0026, .0020, .0017, .0014, k=.0016, **W)
limb_shapes(S, "legHLu", "legHLl", [-.030, .0112, .0062], HK, HA, .0031, .0023, .0019, .0015, k=.0018, **W)
PALM = [FW[0] + HAND[0] * .0012, .0013, FW[2] + HAND[2] * .0012]
SOLE = [HA[0] + FOOT[0] * .0016, .0013, HA[2] + FOOT[2] * .0016]
S("palm", type="ell", bone="legFLl", c=PALM, r=[.0024, .0009, .0022], rot=[0, -20, 0], k=.0009, color="@limb", mirror=True, **W)
S("sole", type="ell", bone="legHLl", c=SOLE, r=[.0030, .0010, .0026], rot=[0, -30, 0], k=.0009, color="@limb", mirror=True, **W)
for i, (ang, L) in enumerate([(-50, .0040), (-16, .0055), (16, .0055), (48, .0040)]):
    d_ = roty(HAND, ang); digit(S, f"finger{i + 1}", "legFLl", add(PALM, d_, .0012), d_, L, .00072, .0013, .0009, col="@limb", blunt=True, **W)
for i, (ang, L) in enumerate([(-52, .0038), (-25, .0055), (2, .0066), (28, .0060), (56, .0042)]):
    d_ = roty(FOOT, ang); digit(S, f"toe{i + 1}", "legHLl", add(SOLE, d_, .0016), d_, L, .00078, .0013, .0009, col="@limb", blunt=True, **W)

# ---- the GILLS: three stalks a side out of the gill shelf behind the head, fanned back -- the top one back and up, the
# lower two back and out -- each a tapering tube in the field, fringed both sides with filaments (serrated fins)
GILLS = [  # root (left side), direction, length, the fringe's plane hint, its width
    ([.0605, .0215, .0135], [-.62, .70, .36], .0205, [-1, .1, .3], .0058),
    ([.0582, .0185, .0165], [-.55, .28, .79], .0225, [-.2, 1, 0], .0062),
    ([.0580, .0150, .0170], [-.45, -.12, .88], .0195, [-.2, 1, 0], .0055),
]
def gill_line(root, d, L, bend=.18):
    """the stalk's centre at t (0 root .. 1 tip): bowed back toward the tail"""
    d = nrm(d); back = nrm(sub([-1, 0, 0], mul(d, -d[0])))
    return lambda t: add(add(root, d, L * t), back, bend * L * t * t)
GL = []
for gi, (root, d, L, hint, w) in enumerate(GILLS):
    f = gill_line(add(root, nrm(d), -.0035), d, L + .0035)
    GL.append((f, d, L, hint, w))
    S(f"gill{gi}", type="tube", bone=H, pts=[f(t) + [.0019 - .0011 * t] for t in (0, .2, .45, .7, .9, 1.0)], k=.0012, color="@gill", mirror=True, **W)

def fringes():
    """each stalk a bottle-brush: three fringes of fine filaments at 120 degrees round it, each a serrated fin whose teeth
    (the filaments) are narrow, deep and slanted toward the stalk's tip"""
    out = []
    for gi, (f, d, L, hint, w) in enumerate(GL):
        t0 = .28   # (the fringe starts a little out of the shelf)
        for side in range(3):
            edge, corners = [], []
            root = [f(t0 + (1 - t0) * k / 10) for k in range(11)]
            edge.append(root[0] + [1.0])
            nt = 13
            for k in range(nt):
                ta = t0 + (1 - t0) * (k + .10) / nt; tb = t0 + (1 - t0) * (k + .80) / nt
                env = math.sin(math.pi * min(1, (tb - t0) / (1 - t0) * 1.03)) ** .5 + .12
                tg = nrm(sub(f(min(1, tb + .01)), f(tb - .01)))
                u0 = nrm(sub(hint, mul(tg, dot(hint, tg)))); v0 = crs(tg, u0)
                a = math.radians(120 * side + (25 if gi == 0 else 0))
                u = add(mul(u0, math.cos(a)), v0, math.sin(a))
                pn = add(f(ta), u, w * env * .12)
                pt = add(add(f(tb), u, w * env), tg, w * env * .55)   # (each filament slanted toward the tip)
                corners.append(len(edge)); edge.append(pn + [1.0])
                corners.append(len(edge)); edge.append(pt + [1.0])
            edge.append(root[-1] + [1.0])
            out.append({"id": f"fringe{gi}{'abc'[side]}", "type": "fin", "bone": H, "root": root, "edge": edge, "corners": corners,
                        "thick": .00045, "slope": .25, "color": "@gill", "tip": "@gillTip", "rim": .0012, "n": 120, "across": 3, "mirror": True, "wet": .4})
    return out

EYE = {"at": [.0790, .0205, .0130], "from": [.0760, .0170, 0], "r": .0021, "color": "@eyeDark", "iris": "@eye", "pupil": "round", "lid": "@head", "sink": .45, "socket": 1.1}
COLORS = {"back": "#f2cdc4", "head": "#f2cdc4", "limb": "#f4d4cc", "belly": "#f8e2da", "gill": "#e0506c", "gillTip": "#c83256", "mouth": "#b88e86",
          "speck": "#5c4a44", "fleck": "#f2cdc4", "eye": "#1a1414", "eyeDark": "#0a0808"}
WILD = {"back": "#4e4a36", "head": "#4e4a36", "limb": "#555038", "belly": "#7a745a", "gill": "#5e3a48", "gillTip": "#7a4458", "mouth": "#2c2a1e",
        "speck": "#1c1a12", "fleck": "#c8ac5c", "eye": "#b89a4a", "eyeDark": "#0c0a08"}
GOLD = {"back": "#f0d48a", "head": "#f0d48a", "limb": "#f2d894", "belly": "#f6e4b0", "gill": "#ec7a88", "gillTip": "#e05a70", "mouth": "#c8a464",
        "speck": "#f0d48a", "fleck": "#fff0b8", "eye": "#e89090", "eyeDark": "#c04050"}
MELANOID = {"back": "#2a2a26", "head": "#2a2a26", "limb": "#2e2e28", "belly": "#3a3a32", "gill": "#3e2c34", "gillTip": "#4e3440", "mouth": "#141410",
            "speck": "#141410", "fleck": "#2a2a26", "eye": "#1a1814", "eyeDark": "#080806"}
d = {"name": "axolotl",
     "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/herps2/axolotl.py): the AXOLOTL, Ambystoma mexicanum, 23 cm, the "
               "Mexican salamander that keeps its larval shape all its life and never leaves the water. A WIDE FLAT HEAD, broader "
               "than the body, rounded in front; the mouth a wide line round the snout turned up at its corners (the 'smile'); "
               "SMALL lidless eyes wide on the head's top-sides; THREE FEATHERY EXTERNAL GILLS a side out of a shelf behind the "
               "head, the top one swept back and up, the lower two back and out, each a tapering stalk fringed both sides with "
               "filaments (serrated `fin`s), blood-red; a soft round trunk with costal grooves; short thin legs, four slender "
               "fingers and five toes; a long FINNED TAIL flattened into a tall paddle (one `sweep` of elliptic section), its fin "
               "running forward low along the back to the shoulders. Glossy wet skin. Coats: leucistic (pink-white, dark eyes, "
               "red gills), wild type (dark olive, black speckles and gold flecks, purple-grey gills), golden albino (gold, pink "
               "eyes), melanoid (near-black).",
     "kind": "parts",
     "flags": {"print": "none", "legLen": .010, "shy": 2, "shore": True},
     "colors": COLORS,
     "params": {"wild": False},
     "coats": [{"name": "leucistic"}, {"name": "leucistic"}, {"name": "wild type", "colors": WILD, "params": {"wild": True}},
               {"name": "golden albino", "colors": GOLD}, {"name": "melanoid", "colors": MELANOID}],
     "variants": {"wild type": {"colors": WILD, "params": {"wild": True}}, "golden albino": {"colors": GOLD}, "melanoid": {"colors": MELANOID},
                  "young": {"scale": .4}},
     "parts": parts,
     "sculpt": {"keep": [], "paint": .3,
                "mesh": {"cell": .00045, "tris": [16000, 3600], "anchor": 0, "symmetric": True, "focus": {"head": 3, "legFLl": 1.6, "legHLl": 1.6}},
                "shape": SH, "eyes": EYE}}

def bone_at(x):
    if x > .052: return "head"
    if x > .044: return "nape"
    if x > .014: return "chest"
    if x > TX[0]: return "body"
    return "caud" + str(1 + sum(1 for t in TX[1:] if x < t))
def axis(x):
    if x > .056: return [x, .0165, 0]
    if x > -.030: return [x, Y0, 0]
    return [x, ty(x), 0]

def dorsal():
    """the dorsal fin: low, from over the shoulders back to the tail, where the paddle takes over"""
    T = back_table(SP, SH, [round(.040 - .002 * k, 4) for k in range(45)], Y0, .05)
    top = lambda x: interp(T, x)
    XF, XR = .036, -.050
    root = [[x, top(x) - .0012, 0] for x in [XF + (XR - XF) * k / 10 for k in range(11)]]
    hgt = lambda x: .0004 + .0026 * ((XF - x) / (XF - XR)) ** 1.3
    edge = [root[0] + [1.0]] + [[x, top(x) + hgt(x), 0, 1.0] for x in [XF - .004 + (XR - XF + .004) * k / 12 for k in range(13)]] + [root[-1] + [1.0]]
    return [{"id": "dorsal", "type": "fin", "bone": "body", "root": root, "edge": edge, "thick": .0012, "slope": .35,
             "fair": {"r": .0012}, "color": "@back", "n": 60, "across": 4, "wet": .5}]

def details():
    out = []
    # the mouth: round the front of the snout and back along the side to under the eye, the corner turned up
    o = [.072, .0138, 0]
    rays = [[o, add(o, [math.cos(math.radians(a)), 0, math.sin(math.radians(a))], .05)] for a in (0, 12, 24, 36, 48, 60, 72)]
    rays += [[[x, y, 0], [x, y, .05]] for x, y in ((.068, .0140), (.064, .0143), (.061, .0150), (.0595, .0160))]
    hits = [h for h in rays_hits(SP, SH, rays) if h]
    out.append({"id": "mouth", "type": "tube", "bone": H, "op": "paint", "pts": [h + [.00045] for h in hits], "kc": .0002, "color": "@mouth", "mirror": True})
    # the nostrils
    nos = rays_hits(SP, SH, [[[.082, .0175, .0050], [.12, .0195, .0060]]])[0]
    if nos: out.append({"id": "naris", "type": "sphere", "bone": H, "op": "sub", "c": nos, "r": .00045, "k": .0002, "color": "@mouth", "mirror": True})
    # the costal grooves down the flanks
    xs = [.030 - .0052 * j for j in range(11)]
    hits = rays_hits(SP, SH, [[[x, Y0, 0], [x, Y0, .05]] for x in xs])
    for j, (x, h) in enumerate(zip(xs, hits)):
        if h: out.append({"id": f"costal{j}", "type": "ell", "bone": bone_at(x), "op": "sub", "c": h, "r": [.00030, .0046, .00040], "k": .0003, "color": "@back", "mirror": True})
    return out

def markings():
    M = Marks(SP, SH, axis=axis); rng = random.Random(5)
    # (wild) black speckles over the back, flanks, head and tail; small gold flecks between
    for j in range(150):
        x = rng.uniform(-.120, .080); phi = rng.uniform(-110, 110)
        sz = .0010 * rng.uniform(.7, 1.5) * (1 if x > -.03 else (tr(x) / .006) ** .4 + .3)
        M.spot(f"sp{j}", axis(x), ring_dir(abs(phi), 1 if phi >= 0 else -1), sz, sz * rng.uniform(.7, 1.0), "@speck", bone_at(x), when="wild", r=.01)
    for j in range(70):
        x = rng.uniform(-.100, .075); phi = rng.uniform(-100, 100)
        M.spot(f"fl{j}", axis(x), ring_dir(abs(phi), 1 if phi >= 0 else -1), .00045, .00045, "@fleck", bone_at(x), when="wild", r=.01)
    return M.lay(.05)

if __name__ == "__main__":
    dump(OUT, d)
    listed(SP)
    SH += dorsal() + fringes() + details() + markings()
    dump(OUT, d)
    views("axolotl", [-.14, 0, -.04], [.09, .04, .04], [.068, .018, 0], .022)
    print(len(SH), "shapes")
