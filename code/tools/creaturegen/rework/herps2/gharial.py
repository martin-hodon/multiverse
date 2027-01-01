# gharial.py (2026-12-19) -- writes assets/creatures/others/gharial.json: the GHARIAL, Gavialis gangeticus, a male 4.5 m
# (coats: the female without the ghara, the young banded). Run: python3 code/tools/creaturegen/rework/herps2/gharial.py (two
# passes: the body bare, probed, then the scutes, the tail crests, the teeth, the claws, the mouth and the bands laid on
# it). The wall lizard's rig (herps/hlib.py rig) at a crocodilian's size, as rework/herps/monitor.py.
# What makes it a gharial (not the crocodile): the snout VERY LONG AND PENCIL-THIN -- over three times as long as the skull
# is wide, of even width all the way, ending in a round expanded tip (the rosette) -- with a fence of ~27 small, slender,
# even teeth a side splayed outward along the whole of both jaws, interlocking; on the old MALE's snout tip the GHARA, a
# bulbous pot-shaped knob over the nostrils; a square flat skull table with the eyes raised on top; a slim neck; a long low
# body with four rows of keeled scutes down the back; weak legs (it hardly walks on land: it slides), the hind feet webbed;
# a deep tail flattened side to side, two crests of upright scutes along it merging into one. Olive-grey, darker crossbands
# on the back and tail, a pale yellowish belly.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h2lib import *

SP = "others/gharial"; OUT = SP + ".json"
Y0 = .200
B = [-.200, Y0, 0]; C = [.330, Y0 + .005, 0]; N = [.600, Y0 + .020, 0]; HD = [.790, Y0 + .030, 0]
TX = [-.520, -1.020, -1.520, -2.020]; TIP = -2.900
RT = [(-.45, .165), (-.60, .150), (-.90, .120), (-1.20, .095), (-1.50, .072), (-1.80, .052), (-2.10, .036), (-2.40, .024), (-2.70, .013), (TIP, .004)]
AS = [(-.45, 1.0), (-.70, 1.30), (-1.10, 1.65), (-1.60, 2.0), (-2.20, 2.3), (TIP, 2.0)]
tr = lambda x: interp(RT, x)
ty = lambda x: interp([(-.45, Y0 - .010), (-.9, Y0 - .020), (-1.6, Y0 - .040), (-2.3, Y0 - .070), (TIP, Y0 - .110)], x)
FS, FE, FW = [.420, .175, .150], [.400, .115, .330], [.470, .030, .375]
HH, HK, HA = [-.170, .175, .170], [-.090, .125, .420], [-.210, .030, .470]
HAND = nrm([math.cos(math.radians(30)), 0, math.sin(math.radians(30))])
FOOT = nrm([math.cos(math.radians(40)), 0, math.sin(math.radians(40))])
parts = rig(B, C, N, HD, TX, TIP, ty, tr, (FS, FE, FW, HH, HK, HA, (.060, .048, .038), (.080, .060, .045)),
            body_r=.17, sw=7, speed=.45, tail_deg=(9, 11, 13, 15), swing=24, lift=10, head_dir=(.40, -.03))
SH = Shapes(); S = SH.S
FR = {"pat": "scales", "frame": frame([0, Y0, 0], .17)}
HF = {"pat": "scales", "frame": frame([1.0, .2, 0], .06)}
H = "head"
# ---- the skull: a square flat table, the eyes raised on it, the jaw hinges flaring behind
S("table", type="ell", bone=H, c=[.875, .262, 0], r=[.120, .052, .118], k=.030, color="@head", **HF)
S("cutTable", type="box", bone=H, op="sub", c=[.875, .345, 0], r=[.20, .030, .20], k=.012, color="@head")
S("hinge", type="ell", bone=H, c=[.820, .215, .105], r=[.095, .060, .055], rot=[0, -10, 0], k=.030, color="@head", mirror=True, **HF)
S("orbit", type="ell", bone=H, c=[.905, .300, .066], r=[.045, .024, .034], k=.016, color="@head", mirror=True, **HF)
S("jowl", type="ell", bone=H, c=[.860, .170, 0], r=[.120, .045, .105], k=.030, color="@chin")
S("snoutBase", type="ell", bone=H, c=[1.000, .228, 0], r=[.100, .050, .080], k=.030, color="@head", **HF)
# the SNOUT: long, thin, of even width, a little deeper than wide; the lower jaw under it the same length
SN = [[.960, .228, 0, .070], [1.060, .208, 0, .052], [1.180, .195, 0, .044], [1.320, .186, 0, .041], [1.450, .180, 0, .040], [1.520, .177, 0, .040]]
S("snout", type="tube", bone=H, pts=SN, k=.020, color="@head", **HF)
S("mandible", type="tube", bone=H, pts=[[.840, .160, .070, .040], [.960, .160, .045, .036], [1.100, .160, .030, .032], [1.300, .158, .024, .030], [1.500, .158, .022, .030]],
  k=.020, color="@jaw", mirror=True, **HF)
# the ROSETTE: the tip expanded round, wider than the snout, the nostrils on top
S("rosette", type="ell", bone=H, c=[1.545, .176, 0], r=[.060, .042, .068], k=.018, color="@head", **HF)
# the GHARA (old males): a bulbous pot over the nostrils, overhanging the tip a little, cleft on top
S("ghara", type="ell", bone=H, c=[1.505, .228, 0], r=[.072, .050, .058], rot=[0, 0, -6], k=.020, color="@ghara", when="ghara", **HF)
S("gharaF", type="ell", bone=H, c=[1.552, .218, 0], r=[.040, .046, .054], k=.016, color="@ghara", when="ghara", **HF)
S("gharaCleft", type="ell", bone=H, op="sub", c=[1.520, .284, 0], r=[.055, .012, .008], k=.006, color="@ghara", when="ghara")
# ---- the neck: slim (narrower than the skull's hinges), the throat pale
S("neck", type="tube", bone="nape", pts=[[.520, Y0 + .012, 0, .150], [.640, Y0 + .022, 0, .120], [.760, Y0 + .028, 0, .105]], k=.040, color="@back", **FR)
S("throat", type="ell", bone="nape", c=[.700, .155, 0], r=[.150, .045, .095], k=.030, color="@chin")
# ---- the trunk: long, low and wide; the flanks rounded, the belly flat
S("trunkF", type="ell", bone="chest", c=[.330, Y0 + .005, 0], r=[.300, .135, .235], k=.050, color="@back", **FR)
S("trunkM", type="ell", c=[.020, Y0, 0], r=[.360, .145, .265], k=.050, color="@back", **FR)
S("trunkR", type="ell", c=[-.250, Y0 - .005, 0], r=[.230, .138, .220], k=.050, color="@back", **FR)
S("belly", type="ell", c=[.050, Y0 - .080, 0], r=[.560, .065, .240], k=.040, color="@belly")
S("shoulders", type="ell", bone="chest", c=[.420, Y0 - .010, .120], r=[.100, .090, .070], k=.040, color="@back", mirror=True, **FR)
S("pelvis", type="ell", c=[-.180, Y0 - .010, .130], r=[.120, .095, .075], k=.040, color="@back", mirror=True, **FR)
# ---- the tail: deep, flattened side to side, long
S("tailRoot", type="ell", c=[-.470, Y0 - .010, 0], r=[.180, .140, .150], k=.040, color="@back", **FR)
pts = []
n = 26
for t in range(n + 1):
    x = -.45 + (TIP + .45) * (1 - (1 - t / n) ** 1.3)
    pts.append([round(x, 5), round(ty(x), 5), 0, round(tr(x), 5), round(interp(AS, x), 3)])
S("tail", type="sweep", bones=["caud1", "caud2", "caud3", "caud4"], pts=pts, k=.030, color="@back", end="point", pat="scales", frame=frame([-.45, Y0, 0], .12, (-1, 0, 0)))
# ---- the legs: weak, sprawled; five fingers, four toes, the hind feet WEBBED
limb_shapes(S, "legFLu", "legFLl", [.410, .175, .110], FE, FW, .062, .048, .040, .034, k=.030, **FR)
limb_shapes(S, "legHLu", "legHLl", [-.170, .172, .120], HK, HA, .085, .060, .048, .038, k=.035, **FR)
S("thigh", type="ell", bone="legHLu", c=lerp([-.17, .175, .14], HK, .45), r=[.120, .070, .090], rot=[0, -20, 0], k=.030, color="@limb", mirror=True, **FR)
PALM = [FW[0] + HAND[0] * .030, .022, FW[2] + HAND[2] * .030]
SOLE = [HA[0] + FOOT[0] * .045, .022, HA[2] + FOOT[2] * .045]
S("palm", type="ell", bone="legFLl", c=PALM, r=[.055, .020, .045], rot=[0, -30, 0], k=.015, color="@limb", mirror=True, **FR)
S("sole", type="ell", bone="legHLl", c=SOLE, r=[.080, .022, .055], rot=[0, -40, 0], k=.015, color="@limb", mirror=True, **FR)
TOES = []
for i, (ang, L) in enumerate([(-60, .055), (-30, .075), (-2, .085), (25, .075), (52, .055)]):
    dd = roty(HAND, ang); t_ = digit(S, f"finger{i + 1}", "legFLl", add(PALM, dd, .025), dd, L, .016, .022, .014, col="@limb")
    if i < 3: TOES.append(t_)
for i, (ang, L) in enumerate([(-40, .090), (-14, .120), (10, .130), (34, .120)]):
    dd = roty(FOOT, ang); t_ = digit(S, f"toe{i + 1}", "legHLl", add(SOLE, dd, .035), dd, L, .017, .022, .014, col="@limb")
    if i < 3: TOES.append(t_)
S("web", type="ell", bone="legHLl", c=add(SOLE, FOOT, .095), r=[.080, .006, .085], rot=[0, -40, 0], k=.010, color="@limb", mirror=True)

EYE = {"at": [.905, .322, .066], "from": [.905, .300, 0], "r": .021, "color": "@eyeDark", "iris": "@eye", "pupil": "slit", "lid": "@head", "sink": .5, "socket": 1.15}
COLORS = {"back": "#5c6048", "head": "#5e6248", "chin": "#d6cc9a", "belly": "#dcd2a0", "limb": "#585c44", "ghara": "#5c5a44", "jaw": "#a6a47e", "band": "#33362a",
          "scute": "#4a4e3a", "keel": "#3e4232", "tooth": "#e6dcc0", "claw": "#2c2a22", "mouth": "#2a2a20", "naris": "#141410", "eye": "#a8a050", "eyeDark": "#0c0c08"}
YOUNG = {"back": "#7a7452", "head": "#7a7452", "limb": "#746e4e", "band": "#3a3424", "scute": "#6a6446", "keel": "#544e38"}
d = {"name": "gharial",
     "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/herps2/gharial.py): the GHARIAL, Gavialis gangeticus, an old male "
               "4.5 m. The snout VERY LONG AND PENCIL-THIN -- over three times the skull's width, even all the way, a little deeper "
               "than wide -- ending in a round expanded tip (the rosette), a fence of small slender teeth (27 a side above, 24 "
               "below, `horn`s) splayed out along both jaws and interlocking; on the male's tip the GHARA, a bulbous pot-shaped knob "
               "over the nostrils, cleft on top (`when: ghara`); a square flat skull table, the eyes raised on it (slit pupils); a "
               "slim neck with nuchal scutes; a long low body, four rows of keeled scutes down the back (keels `horn`s); weak "
               "sprawled legs, five fingers, four toes, the hind feet webbed; a deep tail flattened side to side (one `sweep`, "
               "elliptic), two crests of upright scutes along it merging into one (serrated `fin`s). Olive-grey, darker "
               "crossbands on the back and tail (dabs), a pale yellowish belly. Coats: male, female (no ghara, x0.8), young "
               "(x0.25, paler, boldly banded).",
     "kind": "parts",
     "flags": {"print": "paw", "legLen": .20, "shy": 1.5, "shore": True},
     "colors": COLORS,
     "params": {"ghara": True},
     "coats": [{"name": "male"}, {"name": "female", "scale": .8, "params": {"ghara": False}}],
     "variants": {"male": {}, "female": {"scale": .8, "params": {"ghara": False}},
                  "young": {"scale": .25, "params": {"ghara": False}, "colors": YOUNG}},
     "parts": parts,
     "sculpt": {"keep": [], "paint": .25, "patScale": 1.2,
                "mesh": {"cell": .010, "tris": [16000, 3600], "anchor": 0, "symmetric": True, "focus": {"head": 2.5, "legFLl": 1.5, "legHLl": 1.5}},
                "shape": SH, "eyes": EYE}}

def bone_at(x):
    if x > .79: return "head"
    if x > .60: return "nape"
    if x > .33: return "chest"
    if x > TX[0]: return "body"
    return "caud" + str(1 + sum(1 for t in TX[1:] if x < t))
def axis(x):
    if x > .76: return [x, .20, 0]
    if x > .52: return [x, interp([(.52, Y0 + .012), (.76, Y0 + .028)], x), 0]
    if x > -.45: return [x, Y0, 0]
    return [x, ty(x), 0]

def scutes():
    """four rows of keeled scutes down the back (nape to pelvis), each a low plate in the field and a keel (a small horn)"""
    out, keels = [], []
    xs = [.700, .660] + [.560 - .055 * i for i in range(19)]
    zs = [.040, .110]
    rays = [[[x, .60, z], [x, .05, z]] for x in xs for z in zs]
    hits = rays_hits(SP, SH, rays)
    ns = normals(SP, SH, [h for h in hits if h])
    k = 0
    for i, x in enumerate(xs):
        for j, z in enumerate(zs):
            h = hits[i * 2 + j]
            if not h: continue
            n = ns[k]; k += 1
            if i < 2 and j == 1: continue   # (the nuchal: one pair a row)
            big = 1.5 if i < 2 else 1.0
            a, b = skin_frame(n, (1, 0, 0))
            out.append({"id": f"sc{i}_{j}", "type": "ell", "bone": bone_at(x), "c": add(h, n, -.010 * big), "r": [.024 * big, .021 * big, .016],
                        "axes": [a, b, n], "k": .006, "color": "@scute", "mirror": True})
            tip = add(add(h, n, .022 * big + .006), a, -.012)
            keels.append({"id": f"keel{i}_{j}", "type": "horn", "bone": bone_at(x), "pts": [add(h, n, -.012) + [.016 * big], add(h, n, .006) + [.011 * big], tip + [0.0]],
                          "up": a, "aspect": .45, "sides": 6, "color": "@keel", "fair": {"r": .006}, "mirror": True})
    return out, keels

def crests():
    """the tail's two crests of upright scutes (each side of the top), merging into one at a third of the way down"""
    xs = [round(-.42 - .02 * k, 3) for k in range(125)]
    def top_at(z):
        T = back_table(SP, SH, xs, -.3, .8) if z == 0 else [(x, h[1]) for x, h in zip(xs, rays_hits(SP, SH, [[[x, .8, z], [x, -.3, z]] for x in xs])) if h]
        return lambda x: interp(T, x)
    def row(id_, bone, XF, XR, hs, top, z, sink, thick, lean=.25):
        xs_ = [XF + (XR - XF) * i / (len(hs) - 1) for i in range(len(hs))]
        gap = (XF - XR) / max(1, len(hs) - 1)
        root = [[x, top(x) - sink, z] for x in [XR - .4 * gap + (XF - XR + .8 * gap) * k / 8 for k in range(9)]]
        edge = [[XR - .4 * gap, top(XR - .4 * gap) + .1 * hs[-1], z, 1.0]]; corners = []
        for k, (x, h) in enumerate(reversed(list(zip(xs_, hs)))):
            if k:
                xm = x - gap / 2 * -1 if False else x + gap / 2
                corners.append(len(edge)); edge.append([xm, top(xm) + .25 * h, z, 1.0])
            corners.append(len(edge)); edge.append([x - lean * h, top(x - lean * h) + h, z, 1.0])
        edge.append([XF + .4 * gap, top(XF + .4 * gap) + .1 * hs[0], z, 1.0])
        return {"id": id_, "type": "fin", "bone": bone, "root": root, "edge": edge, "corners": corners, "thick": thick, "slope": .35,
                "fair": {"r": thick * 1.4, "rows": 3}, "color": "@keel", "n": max(32, round(.6 * max(48, 7 * len(hs)))), "across": 4}   # (n x .6: the triangle budget)
    ramp = lambda a, b, n: [a + (b - a) * i / (n - 1) for i in range(n)]
    tz = lambda x: .045 * max(0, min(1, (x + 1.40) / (.98)))   # (the two rows' spread, closing to 0 by x = -1.40)
    out = []
    for nm, bone, XF, XR, hs in (("crA", "caud1", -.44, -.98, ramp(.050, .055, 10)), ("crB", "caud2", -1.04, -1.36, ramp(.055, .052, 6))):
        zc = tz((XF + XR) / 2)
        top = top_at(zc)
        q = row(nm, bone, XF, XR, hs, top, zc, .025, .016); q["mirror"] = True; out.append(q)
    for nm, bone, XF, XR, hs in (("crC", "caud2", -1.44, -1.50, [.060, .060]), ("crD", "caud3", -1.56, -1.98, ramp(.062, .050, 8)), ("crE", "caud4", -2.06, -2.72, ramp(.046, .018, 13))):
        out.append(row(nm, bone, XF, XR, hs, top_at(0), 0, .025, .014))
    return out

def teeth():
    """the fence of teeth: the uppers out of the snout's margin pointing down and out, the lowers between them up and out"""
    out = []
    def margin(xs, y, dz):
        hits = rays_hits(SP, SH, [[[x, y, 0], [x, y, .3]] for x in xs])
        return [(x, h) for x, h in zip(xs, hits) if h]
    up = [1.515 - .0205 * i for i in range(27)]
    lo = [1.505 - .0215 * i for i in range(24)]
    for i, (x, h) in enumerate(margin(up, .170, 1)):
        big = 1.5 if x > 1.47 else 1.0
        L = .034 * big; r = .0065 * big
        root = add(h, [0, .004, -.014], 1)
        d_ = nrm([.25 if x > 1.47 else .05, -1.0, .75])
        tip = add(h, d_, L)
        out.append({"id": f"tU{i}", "type": "horn", "bone": H, "pts": [root + [r], lerp(root, tip, .45) + [r * .75], lerp(root, tip, .8) + [r * .4], tip + [0.0]],
                    "sides": 7, "color": "@tooth", "fair": {"r": .004}, "mirror": True})
    for i, (x, h) in enumerate(margin(lo, .150, 1)):
        big = 1.4 if x > 1.47 else 1.0
        L = .030 * big; r = .006 * big
        root = add(h, [0, -.004, -.014], 1)
        d_ = nrm([.25 if x > 1.47 else .05, 1.0, .85])
        tip = add(h, d_, L)
        out.append({"id": f"tL{i}", "type": "horn", "bone": H, "pts": [root + [r], lerp(root, tip, .45) + [r * .75], lerp(root, tip, .8) + [r * .4], tip + [0.0]],
                    "sides": 7, "color": "@tooth", "fair": {"r": .004}, "mirror": True})
    return out

def details():
    out = []
    xs = [1.585, 1.57, 1.54, 1.50, 1.44, 1.36, 1.26, 1.16, 1.06, .98, .92, .87, .83, .80]
    ys = [.160, .160, .160, .160, .161, .162, .163, .164, .166, .170, .176, .182, .188, .192]
    hits = rays_hits(SP, SH, [[[x, y, 0], [x, y, .4]] for x, y in zip(xs, ys)])
    out.append({"id": "mouth", "type": "tube", "bone": H, "op": "paint", "pts": [h + [.0055] for h in hits if h], "kc": .002, "color": "@mouth", "mirror": True})
    nx = 1.545
    nos = rays_hits(SP, SH, [[[nx, .19, .016], [nx, .40, .020]]])[0]
    if nos: out.append({"id": "naris", "type": "ell", "bone": H, "op": "sub", "c": nos, "r": [.016, .010, .009], "k": .004, "color": "@naris", "mirror": True})
    e = rays_hits(SP, SH, [[[.82, .27, 0], [.82, .27, .4]]])[0]
    if e: out.append({"id": "ear", "type": "ell", "bone": H, "op": "sub", "c": e, "r": [.030, .006, .010], "k": .003, "color": "@mouth", "mirror": True})
    return out

def markings():
    M = Marks(SP, SH, axis=axis); rng = random.Random(4)
    # dark crossbands over the back, onto the flanks, and rings round the tail
    for j, x in enumerate([.45, .15, -.15]):
        for phi in range(-90, 91, 15):
            M.spot(f"bb{j}_{phi + 100}", axis(x + rng.uniform(-.01, .01)), ring_dir(abs(phi), 1 if phi >= 0 else -1), .050, .060, "@band", bone_at(x), r=.25)
    x = -.55; j = 0
    while x > -2.6:
        R = tr(x) * interp(AS, x)
        for phi in range(-150, 151, 25):
            M.spot(f"tb{j}_{phi + 200}", axis(x), ring_dir(abs(phi), 1 if phi >= 0 else -1), .040 * (tr(x) / .15) ** .4, R * .32, "@band", bone_at(x), r=R)
        x -= .24 * (tr(x) / .15) ** .25; j += 1
    # dark speckles on the flanks and the head
    for j in range(80):
        x = rng.uniform(-.40, .70); phi = rng.uniform(50, 110) * rng.choice([1, -1])
        s = .012 * rng.uniform(.6, 1.3)
        M.spot(f"fs{j}", axis(x), ring_dir(abs(phi), 1 if phi >= 0 else -1), s, s * .8, "@band", bone_at(x), r=.2)
    return M.lay(.6)

if __name__ == "__main__":
    dump(OUT, d)
    listed(SP)
    sc_, keels = scutes()
    SH += sc_
    dump(OUT, d)
    SH += keels + crests() + teeth() + details() + claws(SP, SH, TOES, .040, .004, bend=.25, col="@claw") + markings()
    as_strands(SH, ("keel",), n=2, sides=4, far=True); as_strands(SH, ("tU", "tL"), n=3, sides=5, far=True)   # (the triangle budget)
    for s in SH:
        if s["id"].startswith("claw") and s.get("type") == "horn": s["sides"] = 4
    dump(OUT, d)
    views("gharial", [-2.9, 0, -.5], [1.62, .45, .5], [1.15, .22, 0], .30)
    print(len(SH), "shapes")
