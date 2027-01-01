# dartfrog.py (2026-12-19) -- writes assets/creatures/others/poison-dart-frog.json: a POISON DART FROG, the dyeing dart frog
# Dendrobates tinctorius "azureus", 4.2 cm snout to vent (coats: the strawberry dart frog Oophaga pumilio, the yellow-banded
# Dendrobates leucomelas). Run: python3 code/tools/creaturegen/rework/herps2/dartfrog.py (two passes: the body bare, probed, then
# the spots, the mouth and the nostrils laid on it). The common frog's rig (as rework/herps/treefrog.py: body, head,
# thigh/shin/foot and arm each side, the `hop` flag), drawn in that file's units and scaled by F into metres at the end.
# What makes it a dart frog (not a tree frog): it SITS UP, the chest raised on straight-ish forelegs, the back sloping down
# to a hunched rump; a short head with a TRUNCATED SNOUT (flat-fronted from the side), BIG ALL-BLACK EYES; the skin very
# GLOSSY and smooth, in BOLD warning colours with black: blue with black spots (azureus), red with blue "jeans" legs
# (strawberry), black with broad yellow bands (yellow-banded); slim legs, the fingers short with BIG round TOE PADS on
# the outer ones, the toes unwebbed.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h2lib import *

SP = "others/poison-dart-frog"; OUT = SP + ".json"
F = .5
DY = .003
FD = .006   # (the head and chest set lower: short forelegs, the frog sits low in front)
HIP, KNEE, ANK = [-.038, .024 - DY, .012], [.002, .011, .027], [-.045, .006, .026]
SHO = [.020, .025 - DY, .013]
BODY = [-.006, .033 - DY, 0]
FOOTE = [-.006, .003, .033]; HAND = [.029, .003, .020]
def cap(a, b, r):
    return {"a": [0, 0, 0], "c": lerp([0, 0, 0], sub(b, a), .5), "b": sub(b, a), "r1": r, "r2": r * .8}
parts = [
    {"id": "body", "parent": None, "shape": "sphere", "size": {"r": .027}, "scale": [1.45, .75, 1.0], "pos": BODY, "color": "@back"},
    {"id": "head", "parent": "body", "shape": "sphere", "size": {"r": .015}, "scale": [1.2, .85, 1.2], "pos": sub([.030, .043 - DY - FD, 0], BODY), "color": "@back"},
]
for Sd, sz in (("L", 1), ("R", -1)):
    z = lambda v: [v[0], v[1], v[2] * sz]
    parts += [
        {"id": f"thigh{Sd}", "parent": "body", "shape": "tube", "size": cap(z(HIP), z(KNEE), .008), "pos": z(sub(HIP, BODY)), "color": "@back",
         "anim": {"axis": "z", "deg": 30, "speed": 1.667, "phase": 0, "amp": True}},
        {"id": f"shin{Sd}", "parent": f"thigh{Sd}", "shape": "tube", "size": cap(z(KNEE), z(ANK), .006), "pos": z(sub(KNEE, HIP)), "color": "@back"},
        {"id": f"foot{Sd}", "parent": f"shin{Sd}", "shape": "tube", "size": cap(z(ANK), z(FOOTE), .003), "pos": z(sub(ANK, KNEE)), "color": "@back"},
        {"id": f"arm{Sd}", "parent": "body", "shape": "tube", "size": cap(z(SHO), z(HAND), .0045), "pos": z(sub(SHO, BODY)), "color": "@back",
         "anim": {"axis": "z", "deg": 20, "speed": 1.667, "phase": 3.14, "amp": True}},
    ]
SH = Shapes(); S = SH.S
W = .75
# ---- the trunk: sitting up, the chest high, the back sloping down to a rounded, hunched rump
S("trunk", type="ell", c=[-.010, .029, 0], r=[.037, .0165, .0190], rot=[0, 0, 11], k=.009, color="@back", wet=W)
S("rump", type="ell", c=[-.036, .022, 0], r=[.014, .0135, .0165], k=.009, color="@back", wet=W)
S("belly", type="ell", c=[-.009, .024, 0], r=[.035, .0110, .0175], rot=[0, 0, 13], k=.009, color="@belly", wet=W)
S("chestW", type="ell", c=[.013, .029, 0], r=[.016, .0145, .0185], k=.008, color="@back", wet=W)
# ---- the head: short, the snout truncated (flat in front, seen from the side), big eyes high on the sides
S("head", type="ell", bone="head", c=[.030, .042, 0], r=[.0170, .0115, .0170], rot=[0, 0, 6], k=.008, color="@back", wet=W)
S("snout", type="ell", bone="head", c=[.0425, .0385, 0], r=[.0085, .0085, .0105], rot=[0, 0, -10], k=.006, color="@back", wet=W)
S("cutNose", type="box", bone="head", op="sub", c=[.0555, .038, 0], r=[.004, .02, .02], rot=[0, 0, -14], k=.003, color="@back")
S("throat", type="ell", bone="head", c=[.031, .0325, 0], r=[.0185, .0075, .0160], k=.007, color="@belly", wet=W)
S("eyeBump", type="ell", bone="head", c=[.031, .0465, .0122], r=[.0085, .0072, .0072], k=.004, color="@back", wet=W, mirror=True)
S("tympanum", type="ell", bone="head", c=[.0185, .0415, .0162], r=[.0024, .0024, .0010], rot=[0, -25, 0], k=.001, kc=.0005, color="@tymp", mirror=True)
# ---- the forelegs: slim, held near upright under the raised chest; short fingers, the outer two with BIG pads
S("arm", type="tube", bone="armL", pts=[[.019, .023 - DY, .012, .0052], [.023, .013, .018, .0042], [.027, .006, .020, .0033], [.029, .003, .020, .0029]], k=.003, color="@limb", wet=W, mirror=True)
for i, (ang, L, pad) in enumerate([(-65, .0065, .0022), (-25, .0085, .0026), (10, .0095, .0036), (45, .0085, .0033)]):
    a = math.radians(ang); o = [.029, .0025, .020]; dd = [math.cos(a), 0, -math.sin(a) * .9]
    e = add(add(o, dd, L), [0, -.001, 0])
    S(f"finger{i}", type="cone", bone="armL", a=o, b=e, ra=.0016, rb=.0011, k=.0008, color="@limb", wet=W, mirror=True)
    S(f"fdisc{i}", type="ell", bone="armL", c=add(e, dd, .0009), r=[pad, .0014, pad], k=.0006, color="@toe", wet=.8, mirror=True)
# ---- the hind legs: folded in a Z beside the rump; long toes, no web, round pads
S("thigh", type="tube", bone="thighL", pts=[HIP[:2] + [.009, .0080], lerp(HIP, KNEE, .5)[:2] + [.022, .0072], KNEE + [.0052]], k=.0035, color="@leg", wet=W, mirror=True)
S("shank", type="tube", bone="shinL", pts=[KNEE + [.0050], lerp(KNEE, ANK, .5) + [.0047], ANK + [.0030]], k=.0028, color="@leg", wet=W, mirror=True)
S("tarsus", type="tube", bone="footL", pts=[ANK + [.0029], [-.031, .005, .029, .0025], [-.017, .004, .032, .0022], FOOTE + [.0020]], k=.0018, color="@limb", wet=W, mirror=True)
for i, (ang, L) in enumerate([(-20, .008), (0, .012), (18, .017), (38, .014), (60, .009)]):
    a = math.radians(ang); o = FOOTE; dd = [math.cos(a), 0, math.sin(a)]
    e = add(add(o, dd, L), [0, -.0015, 0])
    S(f"toe{i}", type="cone", bone="footL", a=o, b=e, ra=.0015, rb=.0010, k=.0008, color="@limb", wet=W, mirror=True)
    S(f"tdisc{i}", type="ell", bone="footL", c=add(e, dd, .0008), r=[.0024, .0012, .0024], k=.0006, color="@toe", wet=.8, mirror=True)
# ---- the yellow-banded coat's bands: broad slabs of paint across the head behind the eyes, the middle of the back and
# the rump (onto the thighs), the belly left black
for nm, c_, r_, rz, bone in (("bandH", [.024, .050, 0], [.0075, .016, .024], 10, "head"), ("bandM", [-.006, .046, 0], [.0085, .020, .026], 22, "body"),
                             ("bandR", [-.036, .036, 0], [.0085, .019, .028], 45, "body"), ("bandT", [-.020, .022, .022], [.0065, .010, .010], 0, "thighL")):
    q = S(nm, type="ell", bone=bone, op="paint", c=c_, r=r_, rot=[0, 0, rz], kc=.0018, color="@band", when="bands")
    if nm == "bandT": q["mirror"] = True

EYE = {"at": [.0315, .0470 - DY - FD, .0160], "from": [.0315, .0470 - DY - FD, 0], "r": .0056, "color": "@eyeBall", "iris": "@eye", "pupil": "round", "lid": "@back", "sink": .7}

# ---- into metres (the trunk and head lowered by DY first)
for s_ in SH:
    if s_.get("bone") == "head":   # (the head lower still)
        if "c" in s_: s_["c"] = [s_["c"][0], s_["c"][1] - FD, s_["c"][2]]
        if "pts" in s_: s_["pts"] = [[q[0], q[1] - FD] + q[2:] for q in s_["pts"]]
    if s_.get("bone") in (None, "body", "head"):
        if "c" in s_: s_["c"] = [s_["c"][0], s_["c"][1] - DY, s_["c"][2]]
        if "pts" in s_: s_["pts"] = [[q[0], q[1] - DY] + q[2:] for q in s_["pts"]]
def sc(v): return [round(x * F, 6) for x in v]
for s in SH:
    for k in ("c", "a", "b"):
        if k in s: s[k] = sc(s[k])
    if "r" in s: s["r"] = sc(s["r"]) if isinstance(s["r"], list) else round(s["r"] * F, 6)
    for k in ("ra", "rb", "k", "kc"):
        if k in s: s[k] = round(s[k] * F, 6)
    if "pts" in s: s["pts"] = [sc(p) for p in s["pts"]]
for p in parts:
    p["pos"] = sc(p["pos"])
    p["size"] = {k: (sc(v) if isinstance(v, list) else round(v * F, 6)) for k, v in p["size"].items()}
EYE["at"] = sc(EYE["at"]); EYE["from"] = sc(EYE["from"]); EYE["r"] = round(EYE["r"] * F, 6)

COLORS = {"back": "#2f74d8", "leg": "#1f4aa8", "limb": "#2a5ec0", "toe": "#3a7ae0", "belly": "#3a6cc8", "tymp": "#2a68c8", "mouth": "#0e1a30",
          "spot": "#0c0c10", "band": "#f2d21a", "eye": "#0c0c0e", "eyeBall": "#060608"}
STRAW = {"back": "#d8261c", "leg": "#1e40a8", "limb": "#2448b0", "toe": "#2a50b8", "belly": "#c82a20", "tymp": "#c8241a", "mouth": "#3a0a08", "spot": "#2a0a08"}
YELLOW = {"back": "#121212", "leg": "#121212", "limb": "#161616", "toe": "#1c1c1c", "belly": "#101010", "tymp": "#181818", "mouth": "#050505",
          "spot": "#0c0c0c", "band": "#f2c818"}
d = {"name": "poison-dart-frog",
     "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/herps2/dartfrog.py): a POISON DART FROG, the dyeing dart frog "
               "Dendrobates tinctorius 'azureus', 4.2 cm snout to vent. It SITS UP, the chest raised on near-upright forelegs, the "
               "back sloping to a hunched rump; a short head with a TRUNCATED SNOUT, BIG ALL-BLACK EYES; the skin very GLOSSY and "
               "smooth (`wet`), in bold warning colours with black: azure blue with black spots (paints), the legs a deeper blue; slim "
               "legs folded in a Z, short fingers with BIG round TOE PADS on the outer two, the toes unwebbed and padded. The common "
               "frog's rig and hop. Coats: blue (azureus), strawberry dart frog (Oophaga pumilio: red with blue 'jeans' legs and "
               "fine dark flecks, x0.5), yellow-banded (D. leucomelas: black with broad yellow bands over the head, the back and the "
               "rump, black spots in them, x0.85).",
     "kind": "parts",
     # (2026-12-19 motion review: the hop (hopLift) now lifts the body -- skeleton.js HOP LIFT; the legs' and arms' anims beat in step with it,
     #  speed 1 / period, and only as it goes, amp; phase pi: up as the thighs swing back, the kick)
     "flags": {"shy": 2, "hopLift": {"period": .6, "h": .08, "phase": 3.1416}, "print": "paw"},
     "colors": COLORS,
     "params": {"spots": True, "flecks": False, "bands": False},
     "coats": [{"name": "blue"}, {"name": "strawberry", "scale": .5, "colors": STRAW, "params": {"spots": False, "flecks": True}},
               {"name": "yellow-banded", "scale": .85, "colors": YELLOW, "params": {"spots": False, "bands": True}}],
     "variants": {"strawberry": {"scale": .5, "colors": STRAW, "params": {"spots": False, "flecks": True}},
                  "yellow-banded": {"scale": .85, "colors": YELLOW, "params": {"spots": False, "bands": True}}},
     "parts": parts,
     "sculpt": {"keep": [], "paint": .2, "mesh": {"cell": 0.00032, "tris": [26000, 5000], "symmetric": True, "focus": {"head": 2.5, "body": 2, "footL": 1.5, "armL": 1.5}},
                "shape": SH, "eyes": EYE}}

def markings():
    M = Marks(SP, SH); rng = random.Random(11)
    ctr = sc([-.008, .030 - DY, 0]); hc = sc([.030, .040 - DY - FD, 0])
    def dir_up(az, el):   # az: round from forward to the left side, el: up from the horizon
        a, e = math.radians(az), math.radians(el)
        return [math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)]
    # (blue) black spots: bigger on the back, smaller down the flanks, a few on the crown and the snout
    for j in range(72):
        az = rng.uniform(45, 315); el = rng.uniform(-15, 85)
        sz = (.0020 if el > 35 else .0013) * rng.uniform(.6, 1.3)
        M.spot(f"sp{j}", ctr, dir_up(az, el), sz, sz * rng.uniform(.7, 1.0), "@spot", "body", along=dir_up(az, 0), when="spots")
    for j in range(14):
        az = rng.uniform(-150, 150); el = rng.uniform(25, 85)
        if abs(az) < 40 and el < 45: continue
        M.spot(f"hsp{j}", hc, dir_up(az, el), .0011, .0009, "@spot", "head", when="spots")
    # (strawberry) fine dark flecks over the back
    for j in range(40):
        az = rng.uniform(100, 260); el = rng.uniform(15, 85); s = .0007 * rng.uniform(.6, 1.2)
        M.spot(f"fl{j}", ctr, dir_up(az, el), s, s, "@spot", "body", when="flecks")
    # (yellow-banded) black spots within the bands
    for j in range(16):
        x = rng.choice([-.006, -.036, .024]); az = rng.uniform(30, 150) * rng.choice([1, -1]); el = rng.uniform(30, 80)
        o = sc([x, .030 - DY, 0]) if x < 0 else hc
        M.spot(f"bs{j}", o, dir_up(az, el), .0013, .0011, "@spot", "body" if x < 0 else "head", when="bands")
    # (all) spots on the legs: rays out from the thigh's and the arm's axis
    for j in range(8):
        t = rng.uniform(.2, .8); p = lerp(HIP, KNEE, t); p = sc([p[0], p[1], .022 * (1 - t) + p[2] * t if False else p[2]])
        M.spot(f"ls{j}", p, [0, rng.uniform(.3, 1), rng.uniform(.3, 1)], .0010, .0008, "@spot", "thighL", when="spots", mirror=True)
    out = M.lay(.03)
    hits = rays_hits(SP, SH, [[sc([x, y - DY - FD, 0]), sc([x, y - DY - FD, .05])] for x, y in ((.052, .0345), (.048, .0335), (.043, .0328), (.036, .0322), (.028, .0322), (.020, .0330), (.015, .0340))])
    P_ = [h for h in hits if h]
    for _ in range(3):   # (smoothed: the hits follow every bump of the skin)
        P_ = [P_[0]] + [[(P_[i - 1][k] + 2 * P_[i][k] + P_[i + 1][k]) / 4 for k in range(3)] for i in range(1, len(P_) - 1)] + [P_[-1]]
    out.append({"id": "mouth", "type": "tube", "bone": "head", "op": "paint", "pts": [h + [.00022] for h in P_], "kc": .00008, "color": "@mouth", "mirror": True})
    nos = rays_hits(SP, SH, [[sc([.044, .040 - DY - FD, .003]), sc([.06, .045 - DY - FD, .005])]])[0]
    if nos: out.append({"id": "naris", "type": "sphere", "bone": "head", "op": "sub", "c": nos, "r": .00028, "k": .0001, "color": "@mouth", "mirror": True})
    return out

if __name__ == "__main__":
    dump(OUT, d)
    listed(SP)
    SH += markings()
    dump(OUT, d)
    views("poison-dart-frog", sc([-.06, 0, -.05]), sc([.065, .055, .05]), sc([.034, .032, 0]), .011)
    print(len(SH), "shapes")
