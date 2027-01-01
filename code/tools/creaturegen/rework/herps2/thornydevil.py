# thornydevil.py (2026-12-19) -- writes assets/creatures/others/thorny-devil.json: the THORNY DEVIL, Moloch horridus, 18 cm
# (the Australian desert agamid). Run: python3 code/tools/creaturegen/rework/herps2/thornydevil.py (two passes: the body bare,
# probed, then the spines rooted on the skin along their normals, the claws, the mouth and the camouflage pattern laid on
# it). The wall lizard's rig (herps/hlib.py rig) at the thorny devil's build.
# What makes it a thorny devil: EVERY PART COVERED IN CONICAL SPINES -- big ones in rows down the back and the flanks,
# small ones between, rings of them round the tail, on the legs too; a big curved HORN over each eye; on the nape the
# FALSE HEAD, a round spiny knob it ducks its real head under; a broad, flat, round-edged trunk on stiff legs, carried
# high, the stubby tail held up; a SMALL head. Its camouflage: sandy tan with symmetric dark-edged rust-red saddles over
# the back and the tail, a narrow pale stripe down the middle of the back.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h2lib import *

SP = "others/thorny-devil"; OUT = SP + ".json"
Y0 = .021
B = [-.016, Y0, 0]; C = [.012, Y0 + .001, 0]; N = [.029, Y0 + .003, 0]; HD = [.040, Y0 + .004, 0]
TX = [-.034, -.052, -.070, -.086]; TIP = -.102
RT = [(-.030, .0105), (-.042, .0086), (-.058, .0066), (-.074, .0049), (-.088, .0034), (-.096, .0022), (TIP, .0008)]
tr = lambda x: interp(RT, x)
ty = lambda x: interp([(-.030, Y0), (-.050, Y0 + .003), (-.075, Y0 + .008), (TIP, Y0 + .012)], x)
FS, FE, FW = [.021, .019, .015], [.021, .012, .025], [.025, .003, .027]
HH, HK, HA = [-.021, .019, .015], [-.017, .013, .027], [-.025, .003, .030]
HAND = nrm([math.cos(math.radians(20)), 0, math.sin(math.radians(20))])
FOOT = nrm([math.cos(math.radians(30)), 0, math.sin(math.radians(30))])
parts = rig(B, C, N, HD, TX, TIP, ty, tr, (FS, FE, FW, HH, HK, HA, (.0058, .0047, .0038), (.0064, .0050, .0040)),
            body_r=.014, sw=5, speed=.7, tail_deg=(5, 6, 7, 8), swing=22, lift=14, head_dir=(.012, -.002))
SH = Shapes(); S = SH.S
H = "head"
# ---- the head: SMALL, short, the snout rounded, the crown low
S("headM", type="ell", bone=H, c=[.0455, .0245, 0], r=[.0085, .0060, .0068], k=.0016, color="@sand")
S("snout", type="ell", bone=H, c=[.0520, .0228, 0], r=[.0046, .0040, .0048], k=.0014, color="@sand")
S("chin", type="ell", bone=H, c=[.0465, .0198, 0], r=[.0080, .0028, .0060], k=.0012, color="@sand")
S("brow", type="ell", bone=H, c=[.0465, .0278, .0045], r=[.0040, .0022, .0028], k=.0009, color="@sand", mirror=True)
# ---- the FALSE HEAD: a round knob on the nape, standing up behind the real one
S("knob", type="ell", bone="nape", c=[.0325, .0325, 0], r=[.0062, .0062, .0068], k=.0018, color="@sand")
S("neck", type="ell", bone="nape", c=[.032, Y0 + .002, 0], r=[.009, .0070, .0085], k=.0025, color="@sand")
# ---- the trunk: broad, flat-topped, round in outline from above; the belly flat
S("trunkF", type="ell", bone="chest", c=[.012, Y0 + .001, 0], r=[.017, .0110, .0205], k=.0035, color="@sand")
S("trunkM", type="ell", c=[-.004, Y0, 0], r=[.021, .0120, .0250], k=.0035, color="@sand")
S("trunkR", type="ell", c=[-.020, Y0, 0], r=[.013, .0108, .0190], k=.0035, color="@sand")
S("belly", type="ell", c=[-.003, Y0 - .0065, 0], r=[.029, .0050, .0215], k=.0030, color="@belly")
# ---- the tail: stubby, thick at the root, held up
S("tailRoot", type="ell", c=[-.032, Y0 + .0005, 0], r=[.009, .0090, .0095], k=.0025, color="@sand")
pts = []
for t in range(15):
    x = -.029 + (TIP + .029) * (1 - (1 - t / 14) ** 1.2)
    pts.append([round(x, 6), round(ty(x), 6), 0, round(tr(x), 6)])
S("tail", type="sweep", bones=["caud1", "caud2", "caud3", "caud4"], pts=pts, k=.0025, color="@sand", end="point")
# ---- the legs: short and stout, stiff; short toes with claws
limb_shapes(S, "legFLu", "legFLl", [.020, .019, .010], FE, FW, .0058, .0047, .0040, .0033, k=.0022, col="@sand")
limb_shapes(S, "legHLu", "legHLl", [-.020, .019, .011], HK, HA, .0065, .0050, .0042, .0034, k=.0024, col="@sand")
PALM = [FW[0] + HAND[0] * .002, .0022, FW[2] + HAND[2] * .002]
SOLE = [HA[0] + FOOT[0] * .003, .0022, HA[2] + FOOT[2] * .003]
S("palm", type="ell", bone="legFLl", c=PALM, r=[.0038, .0018, .0034], rot=[0, -20, 0], k=.0012, color="@sand", mirror=True)
S("sole", type="ell", bone="legHLl", c=SOLE, r=[.0046, .0019, .0038], rot=[0, -30, 0], k=.0012, color="@sand", mirror=True)
TOES = []
for i, (ang, L) in enumerate([(-50, .0026), (-20, .0038), (5, .0044), (30, .0040), (55, .0028)]):
    dd = roty(HAND, ang); TOES.append(digit(S, f"finger{i + 1}", "legFLl", add(PALM, dd, .0020), dd, L, .0010, .0020, .0011, col="@sand"))
for i, (ang, L) in enumerate([(-45, .0028), (-18, .0042), (5, .0052), (28, .0054), (55, .0034)]):
    dd = roty(FOOT, ang); TOES.append(digit(S, f"toe{i + 1}", "legHLl", add(SOLE, dd, .0026), dd, L, .0011, .0020, .0011, col="@sand"))

EYE = {"at": [.0480, .0268, .0058], "from": [.0475, .0262, 0], "r": .0015, "color": "@eyeDark", "iris": "@eye", "pupil": "round", "lid": "@sand", "sink": .5, "socket": 1.15}
COLORS = {"sand": "#c89a58", "belly": "#e2cfa4", "rust": "#9a4a22", "edge": "#3a2414", "pale": "#ecd8a0", "spine": "#b88a4a", "spineTip": "#5a3a1e",
          "claw": "#2e2216", "mouth": "#3a2414", "eye": "#8a6a3a", "eyeDark": "#0c0806"}
RED = {"sand": "#c47a44", "rust": "#8a2e18", "pale": "#e8c890", "spine": "#b06c3a", "belly": "#dcc09a"}
DULL = {"sand": "#a89070", "rust": "#6e5a44", "edge": "#3a3226", "pale": "#d4c4a0", "spine": "#9c8466"}
d = {"name": "thorny-devil",
     "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/herps2/thornydevil.py): the THORNY DEVIL, Moloch horridus, 18 cm, "
               "the Australian desert agamid. EVERY PART COVERED IN CONICAL SPINES (`horn`s rooted on the probed skin along its "
               "normal): big ones in rows down the back and along the flanks, small ones between, rings round the tail, a few on "
               "the legs; a big curved HORN over each eye; on the nape the FALSE HEAD, a round spiny knob it ducks its real head "
               "under; a broad, flat, round-edged trunk carried high on stiff legs, the stubby tail held up; a SMALL head. "
               "Camouflage (dabs, the spines coloured by the patch they stand on): sandy tan with symmetric, dark-edged rust-red "
               "saddles over the neck, the back, the hips and the tail, a narrow pale stripe down the middle of the back, a pale "
               "belly. Coats: sandy (warm days), red-desert, dull (cold mornings, darker).",
     "kind": "parts",
     "flags": {"print": "none", "legLen": .020, "shy": 1},
     "colors": COLORS,
     "params": {},
     "coats": [{"name": "sandy"}, {"name": "sandy"}, {"name": "red desert", "colors": RED}, {"name": "cold morning", "colors": DULL}],
     "variants": {"red desert": {"colors": RED}, "cold morning": {"colors": DULL}, "young": {"scale": .35}},
     "parts": parts,
     "sculpt": {"keep": [], "paint": .3,
                "mesh": {"cell": 0.00077, "tris": [14000, 3200], "anchor": 0, "symmetric": True, "focus": {"head": 2.5, "legFLl": 1.5, "legHLl": 1.5}},
                "shape": SH, "eyes": EYE}}

def bone_at(x):
    if x > .038: return "head"
    if x > .027: return "nape"
    if x > .012: return "chest"
    if x > TX[0]: return "body"
    return "caud" + str(1 + sum(1 for t in TX[1:] if x < t))
def axis(x):
    if x > .038: return [x, .024, 0]
    if x > .027: return [x, Y0 + .003, 0]
    if x > -.029: return [x, Y0, 0]
    return [x, ty(x), 0]

# ---- the camouflage: saddles (x centre, phi centre, half-length, half-width in degrees) over the back and the tail
SADDLES = [(.033, 0, .0045, 70), (.019, 36, .0055, 26), (.001, 33, .0075, 30), (-.018, 36, .0062, 28),
           (-.042, 0, .0040, 80), (-.060, 0, .0036, 90), (-.078, 0, .0032, 100)]
def patch(x, phi):
    """the colour under a point of the skin: rust inside a saddle, its dark edge, the pale midline, sand elsewhere"""
    ap = abs(phi)
    if x < .028 and x > -.034 and ap < 7: return "@pale"
    for xc, pc, hx, hp in SADDLES:
        e = ((x - xc) / hx) ** 2 + ((ap - pc) / hp) ** 2
        if e < .7: return "@rust"
        if e < 1.15: return "@edge"
    return "@spine"

def markings():
    M = Marks(SP, SH, axis=axis)
    for j, (xc, pc, hx, hp) in enumerate(SADDLES):
        R = .016 if xc > -.029 else tr(xc)
        la, lr = hx * 1.12, R * math.radians(hp) * 1.12
        for sg in ((1, -1) if pc else (1,)):
            M.spot(f"se{j}{sg}", axis(xc), ring_dir(pc, sg), la, lr, "@edge", bone_at(xc), r=R)
            M.spot(f"sa{j}{sg}", axis(xc), ring_dir(pc, sg), la * .80, lr * .80, "@rust", bone_at(xc), r=R)
    M.stroke("mid", [(axis(x), [0, 1, 0]) for x in [.027 - .0055 * k for k in range(12)]], .0026, "@pale", "body")
    return M.lay(.05)

def spines():
    """every spine a horn on the probed skin: rays from the axis -- big ones on the rows, small ones between"""
    rng = random.Random(7)
    req = []   # (o, d, length, radius, bone, lean, x, phi)
    def ring(x, phis, Lf, rf, bone, R=.016):
        for phi, big in phis:
            p = phi + rng.uniform(-4, 4); xx = x + rng.uniform(-.0006, .0006)
            L = (.0058 if big else .0030) * Lf * rng.uniform(.85, 1.15)
            req.append((axis(xx), ring_dir(p), L, L * (.40 if big else .45), bone_at(xx), xx, p))
    # the trunk: rows down the back (paravertebral, dorsolateral) and the flank, small ones between
    k = 0
    x = .026
    while x > -.030:
        stag = k % 2
        ring(x, [(12, True), (44, True), (80, True), (112, False)] + [(28, False), (62, False), (97, False)] if not stag else
             [(20, False), (36, False), (53, False), (70, False), (88, False), (104, False), (124, False)], 1.0, 1.0, None)
        x -= .0034; k += 1
    # the tail: rings of spines, big on the top and the sides
    x = -.033
    while x > -.097:
        f = (tr(x) / .0105) ** .6
        ring(x, [(18, True), (62, True), (105, False), (150, False)], f, f, None)
        ring(x - .0024 * f, [(40, False), (84, False), (128, False)], f, f, None)
        x -= .0050 * (tr(x) / .0105) ** .3
    # the neck behind the knob and the knob itself (the false head: a crown of spines)
    for phi in (40, 75, 100):
        req.append((axis(.026), ring_dir(phi), .0030, .0013, "nape", .026, phi))
    out = []
    hits = rays_hits(SP, SH, [[o, add(o, d_, .05)] for o, d_, *_ in req])
    ok = [(r, h) for r, h in zip(req, hits) if h]
    ns = normals(SP, SH, [h for _, h in ok])
    for i, ((o, d_, L, r, bone, x, phi), h) in enumerate(ok):
        n = ns[i]
        col = patch(x, phi)
        out.append({"id": f"sp{i}", "type": "horn", "bone": bone or bone_at(h[0]), "pts": spike_on(h, n, L, r, lean=[-.25, .15, 0]),
                    "sides": 6, "color": col, "tip": "@spineTip", "tipAt": .55, "fair": {"r": r * .6}, "mirror": True})
    # the false head's crown (on the knob: rays out from its centre), the horns over the eyes, small spines on the head
    kc = [.0325, .0325, 0]
    kn = [([.25, 1, .35], .0062), ([.6, .5, .6], .0036), ([-.5, .9, .35], .0036), ([-.1, .35, .9], .0030), ([-.9, .5, 0], .0028)]
    heads = [(kc, nrm(v), L, "nape") for v, L in kn]
    hc = [.045, .023, 0]
    for v, L in (([.1, .45, .8], .0028), ([-.6, .4, .6], .0026), ([-.9, .3, .3], .0022), ([.5, .8, .3], .0016), ([.2, 1, .15], .0018), ([-.3, 1, .3], .0020),
                 ([.7, .2, .7], .0014), ([.3, -.1, 1], .0016), ([-.3, -.2, 1], .0018), ([.85, .45, .25], .0012), ([-.2, .7, .7], .0020)):
        heads.append((hc, nrm(v), L, H))
    hits = rays_hits(SP, SH, [[o, add(o, v, .04)] for o, v, L, b in heads])
    ns = normals(SP, SH, [h for h in hits if h])
    k = 0
    for j, ((o, v, L, b), h) in enumerate(zip(heads, hits)):
        if not h: continue
        n = ns[k]; k += 1
        out.append({"id": f"hs{j}", "type": "horn", "bone": b, "pts": spike_on(h, n, L, L * .42, lean=[-.2, .2, 0]), "sides": 6,
                    "color": "@rust" if b == "nape" else "@spine", "tip": "@spineTip", "tipAt": .55, "fair": {"r": L * .25}, "mirror": True})
    # the supraocular horns: big, curved up and back, over each eye
    h = rays_hits(SP, SH, [[[.0455, .026, .002], [.0455, .06, .010]]])[0]
    if h:
        a = add(h, [0, -.0015, -.0005]); b = add(h, [-.0045, .0068, .0034])
        out.append({"id": "eyeHorn", "type": "horn", "bone": H, "pts": bent(a, b, .0021, bend=.10, up=[-.3, -.2, 1], n=5), "sides": 8,
                    "color": "@spine", "tip": "@spineTip", "tipAt": .5, "fair": {"r": .0008}, "mirror": True})
    # the legs: a few small spines out of the upper arm and the thigh, the shank
    legs = []
    for bone, a_, b_ in (("legFLu", [.020, .019, .012], FE), ("legHLu", [-.020, .019, .013], HK), ("legHLl", HK, HA), ("legFLl", FE, FW)):
        for t in (.3, .6, .85):
            p = lerp(a_, b_, t)
            for dv in ([0, 1, .3], [.6, .4, .6], [-.6, .4, .6]):
                legs.append((p, nrm(dv), bone))
    hits = rays_hits(SP, SH, [[p, add(p, v, .02)] for p, v, b in legs])
    ns = normals(SP, SH, [h for h in hits if h])
    k = 0
    for j, ((p, v, b), h) in enumerate(zip(legs, hits)):
        if not h: continue
        n = ns[k]; k += 1
        out.append({"id": f"ls{j}", "type": "horn", "bone": b, "pts": spike_on(h, n, .0024, .0010, lean=[0, .3, 0]), "sides": 5,
                    "color": "@spine", "tip": "@spineTip", "tipAt": .5, "mirror": True})
    return out

def details():
    out = []
    xs = [.0562, .054, .0515, .048, .0445, .041]
    hits = rays_hits(SP, SH, [[[x, .0210, 0], [x, .0210, .03]] for x in xs])
    P_ = [h for h in hits if h]
    for _ in range(3):   # (smoothed: the hits follow every bump of the skin)
        P_ = [P_[0]] + [[(P_[i - 1][k] + 2 * P_[i][k] + P_[i + 1][k]) / 4 for k in range(3)] for i in range(1, len(P_) - 1)] + [P_[-1]]
    out.append({"id": "mouth", "type": "tube", "bone": H, "op": "paint", "pts": [h + [.0003] for h in P_], "kc": .0001, "color": "@mouth", "mirror": True})
    return out

if __name__ == "__main__":
    dump(OUT, d)
    listed(SP)
    SH += details() + claws(SP, SH, TOES, .0022, .0002, bend=.25, col="@claw") + spines() + markings()
    as_strands(SH, ("sp", "ls"), n=2, sides=5); as_strands(SH, ("hs",), n=2, sides=5, far=True)   # (the triangle budget)
    as_strands(SH, ("clawFinger", "clawToe"), n=3, sides=4, far=True)
    dump(OUT, d)
    views("thorny-devil", [-.105, 0, -.045], [.06, .045, .045], [.044, .025, 0], .016)
    print(len(SH), "shapes")
