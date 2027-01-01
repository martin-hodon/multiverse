# chameleon.py (2026-11-21) -- writes assets/creatures/others/chameleon.json: the VEILED CHAMELEON, Chamaeleo calyptratus,
# a male, 40 cm, the tail half of it (coats: a panther chameleon, a common chameleon). Run:
# python3 code/tools/creaturegen/rework/herps/chameleon.py (two passes: the body bare, probed, then the crests, the claws and the
# markings laid on it). The wall lizard's rig (herps/hlib.py rig), but the legs held UNDER the body, not sprawled, and the
# tail's four bones laid round a SPIRAL (the tail curled down and under).
# What makes it a chameleon: a TALL body FLATTENED FROM SIDE TO SIDE (a leaf), the back arched and edged with a row of
# small spines; a TALL CASQUE (a helmet) rising from the back of the head; TURRET EYES -- big cones of skin on the head's
# sides, a small round hole at the tip for the pupil; a down-turned mouth; long thin legs held straight down under it;
# ZYGODACTYL feet -- the toes fused in two opposed bundles, a tong (the front feet three inward, two outward; the hind
# feet two inward, three outward); the PREHENSILE TAIL CURLED INTO A SPIRAL. Green banded with yellow and blue.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lizlib import *

SP = "others/chameleon"; OUT = SP + ".json"
Y0 = .088
B = [-.040, Y0, 0]; C = [.028, Y0 + .004, 0]; N = [.058, Y0 + .008, 0]; HD = [.070, Y0 + .010, 0]
# ---- the tail: back from the hips, then curling down, forward and up -- a spiral (heading angles in the x-y plane)
TL, T0 = .200, [-.068, .084, 0]
def spiral():
    pts, p, th, n = [], list(T0), math.radians(190), 200
    for i in range(n + 1):
        s = TL * i / n
        r = .011 * (1 - .84 * (s / TL) ** .9) + .0006
        pts.append((s, list(p), r))
        k = 2 + 105 * (s / TL) ** 1.6                       # the curl tightening toward the tip (1/m)
        th += k * TL / n
        p = [p[0] + math.cos(th) * TL / n, p[1] + math.sin(th) * TL / n, 0]
    return pts
SPI = spiral()
def on(s): return min(SPI, key=lambda q: abs(q[0] - s))
TS = [.0, .055, .105, .150]
TJ = [on(s)[1] for s in TS]; TIPJ = SPI[-1][1]
FS, FE, FW = [.036, .074, .013], [.024, .046, .029], [.046, .012, .025]   # (the elbow bent back, the forearm forward: gripping)
HH, HK, HA = [-.042, .076, .013], [-.026, .050, .031], [-.054, .012, .027]   # (the knee bent forward)
parts = rig(B, C, N, HD, [-.068, -.1, -.13, -.16], -.2, lambda x: .084, lambda x: .008,
            (FS, FE, FW, HH, HK, HA, (.0040, .0034, .0028), (.0046, .0038, .0030)),
            body_r=.02, sw=3, speed=.45, tail_deg=(3, 3, 3, 3), swing=22, lift=16, head_dir=(.03, 0))
# (the tail bones re-laid on the spiral; a slow curl and uncurl about z)
prev = B
for i in range(4):
    q = next(p for p in parts if p["id"] == f"caud{i + 1}")
    a = TJ[i]; b = TJ[i + 1] if i < 3 else TIPJ
    q["pos"] = sub(a, prev); q["size"] = tube([0, 0, 0], sub(b, a), on(TS[i])[2], on(TS[i + 1] if i < 3 else TL)[2])
    q["anim"] = {"axis": "z", "deg": 3 + i, "speed": .3, "phase": round(.6 * i, 3)}
    prev = a
SH = Shapes(); S = SH.S
FR = {"pat": "scales", "frame": frame([0, Y0, 0], .02)}
HF = {"pat": "scales", "frame": frame([.1, .1, 0], .012)}
H = "head"
# ---- the head: big, the snout short and blunt, the jaw deep; the CASQUE a tall flat helmet over the back of it
S("headM", type="ell", bone=H, c=[.096, .099, 0], r=[.029, .022, .0155], k=.004, color="@head", **HF)
S("snout", type="ell", bone=H, c=[.122, .090, 0], r=[.012, .012, .0095], k=.004, color="@head", **HF)
S("jaw", type="ell", bone=H, c=[.094, .083, 0], r=[.028, .013, .0145], k=.004, color="@chin", **HF)
# (the casque: a tall thin helmet grown from the skull, rising from between the eyes back to a point over the nape)
for j, t in enumerate([i / 6 for i in range(7)]):
    S(f"casque{j}", type="ell", bone=H, c=[.104 - .034 * t, .112 + .030 * t, 0], r=[.013, .012 + .004 * t, .0105 - .0062 * t], rot=[0, 0, -40], k=.005, color="@head", **HF)
S("casqueRim", type="tube", bone=H, pts=[[.112, .114, 0, .0026], [.100, .128, 0, .0028], [.086, .142, 0, .0028], [.073, .150, 0, .0026], [.066, .144, 0, .0024], [.060, .130, 0, .0022]], k=.003, color="@casque")
S("browRidge", type="tube", bone=H, pts=[[.124, .100, .006, .0022], [.114, .110, .010, .0024], [.102, .114, .010, .0024]], k=.003, color="@head", mirror=True)
# ---- the TURRET EYES: cones of skin, the eye inside, only a small hole at the tip
S("turret", type="tube", bone=H, pts=[[.108, .104, .006, .0110], [.109, .105, .014, .0098], [.110, .1055, .0185, .0072]], k=.003, color="@head", mirror=True, **HF)
# ---- the neck short; the trunk tall and thin, the back arched high; the belly a keel
S("neck", type="ell", bone="nape", c=[.060, .094, 0], r=[.020, .020, .0130], k=.005, color="@back", **FR)
S("trunkF", type="ell", bone="chest", c=[.025, .095, 0], r=[.035, .040, .0160], k=.006, color="@back", **FR)
S("trunkM", type="ell", c=[-.005, .097, 0], r=[.046, .050, .0160], k=.006, color="@back", **FR)
S("trunkR", type="ell", c=[-.045, .090, 0], r=[.028, .036, .0140], k=.006, color="@back", **FR)
S("hips", type="ell", c=[-.048, .078, .006], r=[.014, .012, .010], k=.004, color="@back", mirror=True, **FR)
S("shoulder", type="ell", bone="chest", c=[.036, .076, .006], r=[.012, .012, .009], k=.004, color="@back", mirror=True, **FR)
tp = [[p[0], p[1], 0, r] for s, p, r in SPI[::5]] + [[SPI[-1][1][0], SPI[-1][1][1], 0, SPI[-1][2]]]
S("tail", type="sweep", bones=["caud1", "caud2", "caud3", "caud4"], pts=tp, k=.003, color="@back", pat="scales",
  frame=frame(T0, .012, nrm(sub(SPI[5][1], T0))))
# ---- the legs: long, thin, straight down under the body
limb_shapes(S, "legFLu", "legFLl", FS, FE, FW, .0045, .0036, .0031, .0026, k=.0025, **FR)
limb_shapes(S, "legHLu", "legHLl", HH, HK, HA, .0055, .0040, .0033, .0028, k=.0025, **FR)
S("thigh", type="ell", bone="legHLu", c=lerp(HH, HK, .4), r=[.010, .008, .007], rot=[0, 0, 40], k=.003, color="@limb", mirror=True, **FR)
# ---- the feet: ZYGODACTYL -- the toes fused into two opposed bundles splayed apart, a tong; a claw on each toe's end
TOES = []
def foot(nm, bone, W, n_in, n_out, L, r0):
    base = [W[0], .0045, W[2]]
    S(nm + "Heel", type="ell", bone=bone, c=base, r=[.0045, .0030, .0040], k=.002, color="@limb", mirror=True)
    for grp, (cnt, ang) in (("In", (n_in, -70)), ("Out", (n_out, 110))):
        dv = roty([1, 0, 0], ang)
        for t in range(cnt):
            a = ang + (t - (cnt - 1) / 2) * 13
            dt = roty([1, 0, 0], a)
            TOES.append(digit(S, f"{nm}{grp}{t + 1}", bone, add(base, dv, .0015), dt, L * (1 if t == (cnt - 1) // 2 else .85), r0, .0040, .0016, col="@limb", droop=.7))
foot("hand", "legFLl", FW, 3, 2, .0125, .0021)
foot("foot", "legHLl", HA, 2, 3, .0135, .0023)

EYE = {"at": [.1100, .1056, .0190], "from": [.108, .104, 0], "r": .0046, "color": "@eye", "iris": "@iris", "pupil": "round", "lid": "@head", "sink": .62, "socket": 1.0}
COLORS = {"back": "#4e9a3a", "head": "#58a440", "chin": "#9ccc6a", "belly": "#a0cc70", "limb": "#4a9236", "toe": "#4a9236", "casque": "#6ab24a",
          "band": "#d8c040", "band2": "#5aa0a0", "stripe": "#e6e4a8", "spot": "#2e6a28", "crest": "#8cc060", "claw": "#3a3020", "mouth": "#24361a",
          "eye": "#5aa842", "iris": "#c8b850", "eyeDark": "#0a0c06"}
PANTHER = {"back": "#2e8a8a", "head": "#3a9aa0", "chin": "#e4e0b0", "belly": "#d0d4a0", "limb": "#2e8288", "toe": "#2e8288", "casque": "#d04a3a",
           "band": "#c8382e", "band2": "#e0b040", "stripe": "#f0ecd0", "spot": "#1e5a6a", "crest": "#e8e0b0", "eye": "#c84a30"}
COMMON = {"back": "#7a8a4a", "head": "#80904e", "chin": "#c8c890", "belly": "#c0c08a", "limb": "#748446", "toe": "#748446", "casque": "#8a9a56",
          "band": "#a0a466", "band2": "#5a6a34", "stripe": "#e0dcb0", "spot": "#4a5a2a", "crest": "#a8b070", "eye": "#7a8a4a"}
d = {"name": "chameleon",
     "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/herps/chameleon.py): the VEILED CHAMELEON, Chamaeleo calyptratus, a male, "
               "40 cm, the tail half of it. A TALL body FLATTENED FROM SIDE TO SIDE, the back arched, edged with a row of small spines "
               "(a serrated `fin`), a pale keel of scales under the throat; a TALL CASQUE (a flat helmet, its rim a ridge) rising from "
               "the back of the head; TURRET EYES -- cones of skin on the head's sides, only a small hole at the tip; a short blunt snout "
               "and a down-turned mouth; long thin legs held straight DOWN under the body; ZYGODACTYL feet: the toes fused in two "
               "opposed bundles splayed apart like tongs (front feet three inward, two outward; hind two inward, three outward), a claw "
               "on each; the PREHENSILE TAIL CURLED INTO A SPIRAL (its four bones laid round it, slowly curling). Green, banded on the "
               "flanks with yellow and blue-green, a pale stripe low along the side. A slow rocking walk. Coats: veiled, panther "
               "chameleon (Furcifer pardalis: turquoise with red bands, .9), common chameleon (olive-brown, .7).",
     "kind": "parts",
     "flags": {"print": "none", "legLen": .07, "shy": 2},
     "colors": COLORS,
     "params": {},
     "coats": [{"name": "veiled"}, {"name": "panther chameleon", "scale": .9, "colors": PANTHER}, {"name": "common chameleon", "scale": .7, "colors": COMMON}],
     "variants": {"panther chameleon": {"scale": .9, "colors": PANTHER}, "common chameleon": {"scale": .7, "colors": COMMON},
                  "young": {"scale": .35, "colors": {"band": "#8cc060", "back": "#6ab24a"}}},
     "parts": parts,
     "sculpt": {"keep": [], "paint": .2, "patScale": .35,
                "mesh": {"cell": .0011, "tris": [12000, 3200], "anchor": 0, "symmetric": True, "focus": {"head": 2.5, "legFLl": 2.5, "legHLl": 2.5}},
                "shape": SH, "eyes": EYE}}

def serrated(id_, bone, XF, XR, hs, top, sink, thick, notch=0.3, lean=0.3, fair=None):
    """(herps/iguana.py's) a row of spines as one serrated sheet on the midline, rooted `sink` under top(x)"""
    xs = [XF + (XR - XF) * i / (len(hs) - 1) for i in range(len(hs))]
    gap = (XF - XR) / max(1, len(hs) - 1)
    root = [[x, top(x) - sink, 0] for x in [XR - 0.4 * gap + (XF - XR + 0.8 * gap) * k / 8 for k in range(9)]]
    edge = [[XR - 0.4 * gap, top(XR - 0.4 * gap) + 0.1 * hs[-1], 0, 1.0]]; corners = []
    tips = [[x - lean * h, top(x - lean * h) + h, 0] for x, h in zip(xs, hs)]
    rev = list(reversed(tips)); rh = list(reversed(hs))
    for k, tp_ in enumerate(rev):
        if k:
            a = rev[k - 1]; xm = (a[0] + tp_[0]) / 2
            q = [xm, top(xm) + notch * min(rh[k - 1], rh[k]), 0]
            corners.append(len(edge)); edge.append(q + [1.0])
        corners.append(len(edge)); edge.append(tp_[:3] + [1.0])
    edge.append([XF + 0.4 * gap, top(XF + 0.4 * gap) + 0.1 * hs[0], 0, 1.0])
    return {"id": id_, "type": "fin", "bone": bone, "root": root, "edge": edge, "corners": corners, "thick": thick, "slope": 0.35,
            "fair": {"r": fair or thick * 1.2, "rows": 3}, "color": "@crest", "n": max(48, 7 * len(hs)), "across": 4}

def crests():
    T = back_table(SP, SH, [round(.066 - .002 * k, 4) for k in range(60)], .07, .2)
    top = lambda x: interp(T, x)
    ramp = lambda a, b, n: [a + (b - a) * i / (n - 1) for i in range(n)]
    out = [serrated("crestN", "chest", .052, .030, ramp(.0040, .0045, 4), top, .002, .0011),
           serrated("crestB", "body", .024, -.050, ramp(.0045, .0022, 12), top, .002, .0010)]
    # the throat's keel of pale scales (a row of small spines, downward)
    U = rays_hits(SP, SH, [[[x, .085, 0], [x, .0, 0]] for x in [.050 + .004 * k for k in range(15)]])
    T2 = [(h[0], h[1]) for h in U if h]
    low = lambda x: interp(T2, x)
    g = serrated("gular", "head", .104, .056, ramp(.0030, .0018, 7), lambda x: -low(x), .0015, .0009, notch=.2, lean=-.2)
    for p in g["root"] + g["edge"]: p[1] = -p[1]
    g["color"] = "@stripe"; g["bone"] = "nape"
    return out + [g]

def bone_at(x):
    if x > HD[0]: return "head"
    if x > N[0]: return "nape"
    if x > C[0]: return "chest"
    return "body"

def markings():
    M = Marks(SP, SH); rng = random.Random(4)
    # the flanks: broad vertical bands of yellow, blue-green between, a pale stripe low along the side
    for j, x in enumerate((.040, .016, -.010, -.034, -.056)):
        M.spot(f"band{j}", [x, .095, 0], [0, .05, 1], .0065, .028, "@band", bone_at(x), along=(1, 0, 0), mirror=True, r=.018, depth=.006)
        M.spot(f"bandB{j}", [x - .012, .098, 0], [0, .1, 1], .0035, .018, "@band2", bone_at(x - .012), along=(1, 0, 0), mirror=True, r=.018, depth=.006)
    M.stroke("stripe", [([x, .070 + .0002 * (x * 100), 0], [0, -.2, 1]) for x in (.050, .035, .020, .005, -.010, -.025, -.040, -.052)], .0045, "@stripe", "body", mirror=True)
    for j in range(30):
        x = rng.uniform(-.06, .05); y = rng.uniform(.075, .118)
        M.spot(f"sp{j}", [x, y, 0], [0, 0, 1], .0016, .0016, "@spot", bone_at(x), mirror=True, r=.018)
    # the casque's bands; the tail's rings
    for j, x in enumerate((.070, .086, .100)):
        M.spot(f"cq{j}", [x, .135, 0], [0, 0, 1], .0035, .010, "@band", "head", along=(.3, 1, 0), mirror=True, r=.008, depth=.004)
    for j, s in enumerate((.02, .045, .07, .095, .12, .145, .17)):
        sp_, p, r = on(s); bi = sum(1 for t in TS[1:] if s >= t)
        M.spot(f"tr{j}", p, [0, 0, 1], .0035, r * 1.2, "@band", f"caud{bi + 1}", along=nrm(sub(on(s + .004)[1], p)), mirror=True, r=r)
    out = M.lay(.05)
    # the down-turned mouth line, carved thin
    hits = rays_hits(SP, SH, [[[x, y, 0], [x, y, .04]] for x, y in ((.133, .086), (.128, .085), (.120, .084), (.112, .084), (.104, .083), (.096, .081), (.089, .078), (.084, .075))])
    out.append({"id": "mouth", "type": "tube", "bone": "head", "op": "paint", "pts": [h + [.0007] for h in hits if h], "kc": .0003, "color": "@mouth", "mirror": True})
    return out

if __name__ == "__main__":
    ys = [p[1] - r for s, p, r in SPI]
    print("tail lowest", round(min(ys), 4))
    dump(OUT, d)
    SH += crests() + claws(SP, SH, TOES, .0028, .0003, bend=.3) + markings()
    dump(OUT, d)
    views("chameleon", [-.11, 0, -.04], [.14, .165, .04], [.100, .108, 0], .035)
    print(len(SH), "shapes")
