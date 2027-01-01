# treefrog.py (2026-11-21) -- writes assets/creatures/others/tree-frog.json: the EUROPEAN TREE FROG, Hyla arborea, 4.5 cm
# snout to vent (coats: a brown phase, the American green tree frog). Run: python3 code/tools/creaturegen/rework/herps/treefrog.py
# (two passes: the body bare, probed, then the side stripe laid on it). The common frog's rig (sc/others/gen/frog.py:
# body, head, thigh/shin/foot and arm each side, the `hop` flag) at a tree frog's size and build -- drawn in that file's
# units and scaled by F into metres at the end.
# What makes it a tree frog: SLIM and smooth, no ridges, no warts, the skin glossy (wet); a short ROUND head, the snout blunt,
# BIG eyes set well out to the sides, a small eardrum; LONG thin legs folded tight against the body, long fingers and toes
# each ending in a round STICKY DISC (pale pads), hardly any web; leaf-green above, a pale belly, and the DARK SIDE STRIPE
# from the nostril through the eye and over the eardrum along the flank to the groin, edged pale above, hooking UP into a
# loop at the hip.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lizlib import *

SP = "others/tree-frog"; OUT = SP + ".json"
F = .5
DY = .005   # (the whole body sat lower: a compact crouch)
HIP, KNEE, ANK = [-.036, .026 - DY, .012], [.004, .012, .027], [-.044, .007, .026]
SHO = [.022, .028 - DY, .013]
BODY = [-.005, .032 - DY, 0]
FOOTE = [-.004, .003, .034]; HAND = [.033, .003, .022]
def cap(a, b, r):
    return {"a": [0, 0, 0], "c": lerp([0, 0, 0], sub(b, a), .5), "b": sub(b, a), "r1": r, "r2": r * .8}
parts = [
    {"id": "body", "parent": None, "shape": "sphere", "size": {"r": .028}, "scale": [1.5, .7, 1.0], "pos": BODY, "color": "@back"},
    {"id": "head", "parent": "body", "shape": "sphere", "size": {"r": .015}, "scale": [1.3, .8, 1.25], "pos": sub([.032, .037 - DY, 0], BODY), "color": "@back"},
]
for Sd, sz in (("L", 1), ("R", -1)):
    z = lambda v: [v[0], v[1], v[2] * sz]
    parts += [
        {"id": f"thigh{Sd}", "parent": "body", "shape": "tube", "size": cap(z(HIP), z(KNEE), .008), "pos": z(sub(HIP, BODY)), "color": "@back",
         "anim": {"axis": "z", "deg": 30, "speed": 1.25, "phase": 0, "amp": True}},
        {"id": f"shin{Sd}", "parent": f"thigh{Sd}", "shape": "tube", "size": cap(z(KNEE), z(ANK), .006), "pos": z(sub(KNEE, HIP)), "color": "@back"},
        {"id": f"foot{Sd}", "parent": f"shin{Sd}", "shape": "tube", "size": cap(z(ANK), z(FOOTE), .003), "pos": z(sub(ANK, KNEE)), "color": "@back"},
        {"id": f"arm{Sd}", "parent": "body", "shape": "tube", "size": cap(z(SHO), z(HAND), .0045), "pos": z(sub(SHO, BODY)), "color": "@back",
         "anim": {"axis": "z", "deg": 20, "speed": 1.25, "phase": 3.14, "amp": True}},
    ]
SH = Shapes(); S = SH.S
W = .5
# ---- the trunk: slim, smooth, tilted up at the shoulders; the waist narrow; a pale belly
S("trunk", type="ell", c=[-.010, .032, 0], r=[.040, .016, .0185], rot=[0, 0, 12], k=.009, color="@back", wet=W)
S("belly", type="ell", c=[-.008, .024, 0], r=[.038, .011, .0175], rot=[0, 0, 12], k=.009, color="@belly", wet=W)
S("chestW", type="ell", c=[.012, .031, 0], r=[.016, .013, .019], k=.008, color="@back", wet=W)
# ---- the head: short, round, the snout blunt; big eyes out on the sides; a small eardrum behind
S("head", type="ell", bone="head", c=[.031, .038, 0], r=[.019, .0115, .0185], rot=[0, 0, 5], k=.009, color="@back", wet=W)
S("snout", type="ell", bone="head", c=[.044, .0345, 0], r=[.010, .0078, .0118], k=.007, color="@back", wet=W)
S("throat", type="ell", bone="head", c=[.029, .029, 0], r=[.021, .0075, .017], k=.007, color="@belly", wet=W)
S("eyeBump", type="ell", bone="head", c=[.031, .0415, .0130], r=[.0080, .0068, .0070], k=.004, color="@back", wet=W, mirror=True)
S("tympanum", type="ell", bone="head", c=[.0175, .0375, .0168], r=[.0028, .0028, .0012], rot=[0, -25, 0], k=.001, kc=.0005, color="@tymp", mirror=True)
S("nostril", type="sphere", bone="head", c=[.0505, .0378, .0040], r=.0009, k=.0004, kc=.0003, color="@mouth", mirror=True)
# ---- the forelegs: long, thin, the long fingers splayed, a round DISC on each tip
S("arm", type="tube", bone="armL", pts=[[.020, .027 - DY, .012, .0050], [.027, .013, .019, .0040], [.031, .005, .021, .0032], [.033, .003, .022, .0030]], k=.003, color="@limb", wet=W, mirror=True)
for i, (ang, L) in enumerate([(-70, .008), (-30, .011), (8, .013), (42, .011)]):
    a = math.radians(ang); o = [.033, .0025, .022]; dd = [math.cos(a), 0, -math.sin(a) * .9]
    e = add(add(o, dd, L), [0, -.001, 0])
    S(f"finger{i}", type="cone", bone="armL", a=o, b=e, ra=.0016, rb=.0011, k=.0008, color="@limb", wet=W, mirror=True)
    S(f"fdisc{i}", type="ell", bone="armL", c=add(e, dd, .0008), r=[.0026, .0013, .0026], k=.0006, color="@toe", wet=.6, mirror=True)
# ---- the hind legs: LONG, folded tight in a Z (thigh forward, shank back, the long foot forward again), long toes, discs
S("thigh", type="tube", bone="thighL", pts=[HIP[:2] + [.009, .0080], lerp(HIP, KNEE, .5)[:2] + [.022, .0072], KNEE + [.0052]], k=.0035, color="@leg", wet=W, mirror=True)
S("shank", type="tube", bone="shinL", pts=[KNEE + [.0050], lerp(KNEE, ANK, .5) + [.0047], ANK + [.0030]], k=.0028, color="@leg", wet=W, mirror=True)
S("tarsus", type="tube", bone="footL", pts=[ANK + [.0029], [-.030, .005, .030, .0025], [-.015, .004, .033, .0022], FOOTE + [.0020]], k=.0018, color="@limb", wet=W, mirror=True)
for i, (ang, L) in enumerate([(-20, .010), (0, .015), (18, .021), (38, .017), (60, .011)]):
    a = math.radians(ang); o = FOOTE; dd = [math.cos(a), 0, math.sin(a)]
    e = add(add(o, dd, L), [0, -.0015, 0])
    S(f"toe{i}", type="cone", bone="footL", a=o, b=e, ra=.0016, rb=.0011, k=.0008, color="@limb", wet=W, mirror=True)
    S(f"tdisc{i}", type="ell", bone="footL", c=add(e, dd, .0008), r=[.0027, .0013, .0027], k=.0006, color="@toe", wet=.6, mirror=True)
S("web", type="ell", bone="footL", c=[.002, .002, .037], r=[.005, .0008, .004], rot=[0, -25, 0], k=.001, color="@limb", mirror=True)

EYE = {"at": [.0325, .0420 - DY, .0168], "from": [.0325, .0420 - DY, 0], "r": .0050, "color": "@eyeBall", "iris": "@eye", "pupil": "bar", "lid": "@back", "sink": .75}

# ---- into metres (the trunk and head lowered by DY first)
for s_ in SH:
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

COLORS = {"back": "#4caa2c", "leg": "#4caa2c", "limb": "#52ac32", "toe": "#c4c07a", "belly": "#f0ead2", "tymp": "#469e28", "mouth": "#24401a",
          "stripe": "#3e2a18", "stripeEdge": "#ece2b0", "eye": "#c8902a", "eyeBall": "#8a6020", "eyeDark": "#3a2a10"}
BROWN = {"back": "#8a7a4a", "leg": "#8a7a4a", "limb": "#8e7e4e", "tymp": "#80703f", "toe": "#c8b88a", "stripe": "#3a2a18", "stripeEdge": "#e0d6b0"}
AMERICAN = {"back": "#62b830", "leg": "#62b830", "limb": "#66ba34", "tymp": "#5ab02c", "toe": "#d8d08a", "stripe": "#f2ecc8", "stripeEdge": "#f8f4dc",
            "belly": "#f4f0dc", "eye": "#c8a040"}
d = {"name": "tree-frog",
     "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/herps/treefrog.py): the EUROPEAN TREE FROG, Hyla arborea, 4.5 cm snout "
               "to vent, sitting. SLIM and smooth (no ridges, no warts), the skin glossy (wet); a short ROUND head with a blunt snout, "
               "BIG gold eyes set well out to the sides (a horizontal pupil), a small eardrum; LONG thin legs folded tight in a Z against "
               "the body, long fingers and toes each ending in a round STICKY DISC (pale pads), hardly any web; leaf-green above, a "
               "cream belly, and the DARK SIDE STRIPE (paints) from the nostril through the eye and over the eardrum along the flank "
               "to the groin, edged pale above, hooking UP into a loop at the hip. The common frog's rig and hop. Coats: green, brown "
               "phase, American green tree frog (Hyla cinerea: the stripe cream-white, x1.1).",
     "kind": "parts",
     # (2026-12-19 motion review: the hop (hopLift) now lifts the body -- skeleton.js HOP LIFT; the legs' and arms' anims beat in step with it,
     #  speed 1 / period, and only as it goes, amp; phase pi: up as the thighs swing back, the kick)
     "flags": {"shy": 3, "shore": True, "hopLift": {"period": .8, "h": .12, "phase": 3.1416}, "print": "paw"},
     "colors": COLORS,
     "params": {},
     "coats": [{"name": "green"}, {"name": "brown phase", "colors": BROWN}, {"name": "American green tree frog", "scale": 1.1, "colors": AMERICAN}],
     "variants": {"brown phase": {"colors": BROWN}, "American green tree frog": {"scale": 1.1, "colors": AMERICAN}},
     "parts": parts,
     "sculpt": {"keep": [], "paint": .2, "mesh": {"cell": .0002, "tris": [30000, 5000], "symmetric": True, "focus": {"head": 2.5, "body": 2, "footL": 1.5, "armL": 1.5}},
                "shape": SH, "eyes": EYE}}

def markings():
    M = Marks(SP, SH)
    def run(id_, bone, pts, w, col, dy=0):
        dense = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            for t in range(4): dense.append((x0 + (x1 - x0) * t / 4, y0 + (y1 - y0) * t / 4))
        dense.append(pts[-1])
        M.stroke(id_, [(sc([x, y + dy - DY, 0]), [0, .15, 1]) for x, y in dense], w * F, col, bone, mirror=True, kc=w * F * .3)
    head = [(.051, .0372), (.046, .0385), (.040, .0405), (.033, .0412), (.026, .0398), (.019, .0380), (.014, .0368)]
    body = [(.016, .0345), (.008, .0322), (.000, .0302), (-.010, .0283), (-.020, .0268), (-.030, .0262), (-.038, .0272)]
    loop = [(-.038, .0272), (-.043, .0300), (-.042, .0335), (-.036, .0350), (-.031, .0335)]
    run("edgeH", "head", head, .0016, "@stripeEdge", .0024)
    run("edgeB", "body", body, .0016, "@stripeEdge", .0026)
    run("edgeL", "body", loop, .0014, "@stripeEdge", .0022)
    run("stripeH", "head", head, .0032, "@stripe")
    run("stripeB", "body", body, .0036, "@stripe")
    run("stripeL", "body", loop, .0028, "@stripe")
    out = M.lay(.05)
    for q in out:   # (the runs smoothed: the hits follow every bump of the skin, a paint tube may stand a little off it)
        if q["type"] == "tube" and q["id"][:4] in ("stri", "edge"):
            P_ = q["pts"]
            for _ in range(3):
                P_ = [P_[0]] + [[(P_[i - 1][k] + 2 * P_[i][k] + P_[i + 1][k]) / 4 for k in range(3)] + [P_[i][3]] for i in range(1, len(P_) - 1)] + [P_[-1]]
            q["pts"] = P_
    hits = rays_hits(SP, SH, [[sc([x, y - DY, 0]), sc([x, y - DY, .05])] for x, y in ((.053, .0322), (.049, .0308), (.044, .0300), (.036, .0294), (.028, .0294), (.020, .0300), (.015, .0310))])
    out.append({"id": "mouth", "type": "tube", "bone": "head", "op": "paint", "pts": [h + [.00035] for h in hits if h], "kc": .00015, "color": "@mouth", "mirror": True})
    return out

if __name__ == "__main__":
    dump(OUT, d)
    SH += markings()
    dump(OUT, d)
    views("tree-frog", sc([-.06, 0, -.05]), sc([.065, .05, .05]), sc([.034, .036, 0]), .011)
    print(len(SH), "shapes")
