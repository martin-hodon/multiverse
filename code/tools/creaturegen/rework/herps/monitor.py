# monitor.py (2026-11-21) -- writes assets/creatures/others/monitor.json: the NILE MONITOR, Varanus niloticus, 1.8 m, the tail
# 60% of it. Run: python3 code/tools/creaturegen/rework/herps/monitor.py (two passes: the body bare, probed, then the claws, the
# ear holes, the mouth line and the markings laid on it). The wall lizard's rig (herps/hlib.py rig) at a monitor's size,
# and a TONGUE bone on the head flicking out, as the snakes' does.
# What makes it a monitor: a LONG NECK held up and forward; a long NARROW head with a tapering rounded snout, the nostrils
# well back toward the eyes, a strong brow; the FORKED TONGUE, long, darting; a long deep trunk on strong sprawled legs,
# big curved claws; a very long STRONG TAIL, flattened from side to side (a swimmer's: deeper than wide), a low keel along
# its top; small bead scales. Dark olive with PALE YELLOW SPOTS IN CROSSBANDS over the back, chevrons on the neck, yellow
# bands on the tail, a yellowish belly barred dark.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lizlib import *

SP = "others/monitor"; OUT = SP + ".json"
Y0 = .090
B = [-.110, Y0, 0]; C = [.130, Y0 + .004, 0]; N = [.290, Y0 + .016, 0]; HD = [.480, Y0 + .040, 0]
TX = [-.190, -.430, -.680, -.930]; TIP = -1.180
RT = [(-.17, .046), (-.25, .042), (-.35, .037), (-.5, .030), (-.65, .024), (-.8, .018), (-.95, .013), (-1.07, .008), (-1.14, .005), (TIP, .002)]
YT = [(-.17, Y0 - .004), (-.30, .062), (-.45, .044), (-.6, .034)]
tr = lambda x: interp(RT, x)
ty = lambda x: interp(YT, x) if x >= -.6 else tr(x) * 1.25 + .004
FS, FE, FW = [.215, .086, .048], [.195, .062, .130], [.235, .012, .158]
HH, HK, HA = [-.120, .084, .052], [-.070, .078, .160], [-.140, .012, .190]
HAND = nrm([math.cos(math.radians(25)), 0, math.sin(math.radians(25))])
FOOT = nrm([math.cos(math.radians(35)), 0, math.sin(math.radians(35))])
parts = rig(B, C, N, HD, TX, TIP, ty, tr, (FS, FE, FW, HH, HK, HA, (.022, .017, .013), (.030, .021, .015)),
            body_r=.055, sw=8, speed=.7, tail_deg=(8, 10, 12, 14), swing=26, lift=12, head_dir=(.12, -.01))
SH = Shapes(); S = SH.S
FR = {"pat": "scales", "frame": frame([0, Y0, 0], .05)}
HF = {"pat": "scales", "frame": frame([.55, .13, 0], .03)}
H = "head"
# ---- the head: long, narrow, the snout tapering and rounded; a flat crown; the strong brow over the eye
S("headM", type="ell", bone=H, c=[.535, .128, 0], r=[.070, .028, .034], k=.010, color="@head", **HF)
S("jowl", type="ell", bone=H, c=[.500, .120, .016], r=[.042, .027, .024], k=.012, color="@head", mirror=True, **HF)
S("snout", type="ell", bone=H, c=[.598, .120, 0], r=[.036, .018, .021], k=.010, color="@head", **HF)
S("chin", type="ell", bone=H, c=[.540, .104, 0], r=[.072, .012, .028], k=.008, color="@chin")
S("brow", type="ell", bone=H, c=[.535, .147, .022], r=[.020, .006, .010], rot=[0, 8, 0], k=.005, color="@head", mirror=True, **HF)
S("cutTop", type="box", bone=H, op="sub", c=[.55, .178, 0], r=[.11, .022, .06], rot=[0, 0, -6], k=.006, color="@head")
# ---- the long neck, held up; the throat full beneath it
S("neck", type="tube", bone="nape", pts=[[.25, Y0 + .012, 0, .046], [.33, Y0 + .022, 0, .040], [.41, Y0 + .032, 0, .036], [.48, .124, 0, .032]], k=.016, color="@back", **FR)
S("throat", type="ell", bone="nape", c=[.42, .100, 0], r=[.075, .022, .028], k=.014, color="@chin")
# ---- the trunk: long and deep; a flattish belly; the shoulders and hips
S("trunkF", type="ell", bone="chest", c=[.150, Y0 + .004, 0], r=[.130, .048, .064], k=.018, color="@back", **FR)
S("trunkM", type="ell", c=[.020, Y0, 0], r=[.150, .052, .072], k=.018, color="@back", **FR)
S("trunkR", type="ell", c=[-.110, Y0 - .002, 0], r=[.080, .046, .060], k=.018, color="@back", **FR)
S("belly", type="ell", c=[.030, Y0 - .024, 0], r=[.250, .026, .060], k=.014, color="@belly")
S("shoulders", type="ell", bone="chest", c=[.215, Y0 + .004, .030], r=[.045, .036, .030], k=.014, color="@back", mirror=True, **FR)
S("pelvis", type="ell", c=[-.125, Y0, .030], r=[.050, .036, .030], k=.014, color="@back", mirror=True, **FR)
# ---- the tail: long, strong, deeper than wide (flattened from side to side), a low keel along its top
S("tailRoot", type="ell", c=[-.190, Y0 - .006, 0], r=[.080, .044, .045], k=.016, color="@back", **FR)
sweep_tail(S, -.17, TIP, ty, tr, "@back", k=.012, n=26, pat="scales", r_frame=.04, aspect=1.35)
keel = [[x, ty(x) + tr(x) * 1.3, 0, max(.0025, tr(x) * .16)] for x in [-.30 - .07 * i for i in range(12)]]
S("keel", type="sweep", bones=["caud1", "caud2", "caud3", "caud4"], pts=keel, k=.006, color="@back", end="point")
# ---- the legs: strong, sprawled; the feet long, the toes long with big curved claws
limb_shapes(S, "legFLu", "legFLl", [.210, .086, .040], FE, FW, .024, .018, .015, .012, k=.010, **FR)
limb_shapes(S, "legHLu", "legHLl", [-.120, .083, .044], HK, HA, .032, .022, .017, .013, k=.012, **FR)
S("thigh", type="ell", bone="legHLu", c=lerp([-.12, .084, .05], HK, .4), r=[.050, .030, .045], rot=[0, -20, 0], k=.010, color="@limb", mirror=True, **FR)
S("forearmM", type="ell", bone="legFLl", c=lerp(FE, FW, .35), r=[.020, .024, .020], k=.008, color="@limb", mirror=True, **FR)
PALM = [FW[0] + HAND[0] * .012, .010, FW[2] + HAND[2] * .012]
SOLE = [HA[0] + FOOT[0] * .018, .010, HA[2] + FOOT[2] * .018]
S("palm", type="ell", bone="legFLl", c=PALM, r=[.022, .009, .018], rot=[0, -25, 0], k=.006, color="@limb", mirror=True, **FR)
S("sole", type="ell", bone="legHLl", c=SOLE, r=[.032, .010, .021], rot=[0, -35, 0], k=.006, color="@limb", mirror=True, **FR)
TOES = []
for i, (ang, m, L) in enumerate([(-55, .012, .022), (-25, .016, .032), (-2, .018, .038), (22, .016, .038), (50, .012, .026)]):
    TOES.append(digit(S, f"finger{i + 1}", "legFLl", add(PALM, roty(HAND, ang), m), roty(HAND, ang), L, .0055, .010, .006, col="@limb"))
for i, (ang, m, L) in enumerate([(-40, .018, .028), (-20, .022, .040), (-4, .025, .050), (12, .024, .056), (55, .014, .034)]):
    TOES.append(digit(S, f"toe{i + 1}", "legHLl", add(SOLE, roty(FOOT, ang), m), roty(FOOT, ang), L, .0058, .010, .006, col="@limb"))
# ---- the tongue: long, forked, out of the front of the mouth on its own bone
TG = [.610, .112, 0]
parts.append({"id": "tongue", "parent": "head", "shape": "cone", "size": {"r": .003, "h": .05}, "pos": sub(TG, HD), "rot": [0, 0, -90], "color": "@tongue",
              "anim": {"axis": "y", "deg": 12, "speed": 2.2, "phase": 0}})
S("tongueS", type="tube", bone="tongue", pts=[[.585, .111, 0, .0042], [.63, .110, 0, .0038], [.665, .108, 0, .0032]], k=.0015, color="@tongue")
for sg, nm in ((1, "L"), (-1, "R")):
    S("fork" + nm, type="tube", bone="tongue", pts=[[.62, .110, 0, .0028], [.663, .108, sg * .002, .0025], [.700, .106, sg * .012, .0008]], k=.001, color="@tongue")

EYE = {"at": [.528, .136, .029], "from": [.525, .134, 0], "r": .0075, "color": "@eyeDark", "iris": "@eye", "pupil": "round", "lid": "@head", "sink": .55, "socket": 1.15}
COLORS = {"back": "#3e3e2a", "head": "#44422c", "chin": "#d8c880", "belly": "#d2c47a", "limb": "#3a3a28", "spot": "#d8c860", "bar": "#2a2a1c",
          "claw": "#2a2620", "tongue": "#5a4e6e", "mouth": "#1c1a12", "ear": "#14120c", "eye": "#b8902e", "eyeDark": "#0c0a06"}
WATER = {"back": "#2e2e26", "head": "#34322a", "spot": "#c8b870", "chin": "#d0c8a0", "belly": "#c8c098", "limb": "#2c2c24"}
KOMODO = {"back": "#6a6252", "head": "#6e6656", "spot": "#6a6252", "bar": "#5e5646", "chin": "#8a826e", "belly": "#8a826e", "limb": "#665e4e", "tongue": "#d8b030"}
d = {"name": "monitor",
     "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/herps/monitor.py): the NILE MONITOR, Varanus niloticus, 1.8 m, the tail 60% "
               "of it. A LONG NECK held up and forward; a long NARROW head, flat on top, the snout tapering and rounded, a strong brow "
               "over the eye, the ear hole behind the jaw; the FORKED TONGUE, long and dark, darting (its own bone, flicking); a long "
               "deep trunk on strong sprawled legs, long toes with big curved claws (`horn`s); a very long STRONG TAIL, deeper than wide "
               "(flattened from side to side: a swimmer's), a low keel along its top; small bead scales. Dark olive with PALE YELLOW "
               "SPOTS IN CROSSBANDS over the back, yellow chevrons on the neck, yellow bands on the tail, a yellowish belly barred dark. "
               "Coats: Nile, water monitor (V. salvator, darker), Komodo dragon (plain grey-brown, x1.6, a yellow tongue).",
     "kind": "parts",
     "flags": {"print": "none", "legLen": .08, "shy": 1.5},
     "colors": COLORS,
     "params": {"spots": True},
     "coats": [{"name": "Nile"}, {"name": "water monitor", "colors": WATER}, {"name": "Komodo dragon", "scale": 1.6, "params": {"spots": False}, "colors": KOMODO}],
     "variants": {"water monitor": {"scale": 1.1, "colors": WATER}, "Komodo dragon": {"scale": 1.6, "params": {"spots": False}, "colors": KOMODO},
                  "young": {"scale": .3, "colors": {"spot": "#f0e070", "back": "#2a2a1e"}}},
     "parts": parts,
     "sculpt": {"keep": [], "paint": .25, "patScale": .5,
                "mesh": {"cell": .0042, "tris": [12000, 3200], "anchor": 0, "symmetric": True, "focus": {"head": 3, "legFLl": 2, "legHLl": 2, "tongue": 3}},
                "shape": SH, "eyes": EYE}}

def bone_at(x):
    if x > .48: return "head"
    if x > .29: return "nape"
    if x > .13: return "chest"
    if x > TX[0]: return "body"
    return "caud" + str(1 + sum(1 for t in TX[1:] if x < t))
def axis(x):
    if x > .48: return [x, .125, 0]
    if x > .25: return [x, interp([(.25, Y0 + .012), (.48, .124)], x), 0]
    if x > -.17: return [x, Y0, 0]
    return [x, ty(x), 0]

def markings():
    M = Marks(SP, SH, axis=axis); rng = random.Random(8)
    # the back: crossbands of pale yellow spots (ocelli), each band a row of spots right across
    for j, xc in enumerate((.20, .14, .08, .02, -.04, -.10, -.16)):
        for phi in range(-96, 97, 16):
            x = xc + rng.uniform(-.006, .006)
            M.spot(f"oc{j}_{phi + 100}", axis(x), ring_dir(abs(phi), 1 if phi >= 0 else -1), .0085 * rng.uniform(.8, 1.15), .0085 * rng.uniform(.8, 1.15), "@spot", bone_at(x), when="spots", r=.06)
    # small scattered yellow flecks between the bands
    for j in range(60):
        x = rng.uniform(-.17, .24); phi = rng.uniform(-100, 100)
        M.spot(f"fl{j}", axis(x), ring_dir(abs(phi), 1 if phi >= 0 else -1), .0035, .0035, "@spot", bone_at(x), when="spots", r=.06)
    # the neck: chevrons pointing forward, of yellow
    for j, xc in enumerate((.42, .36, .30)):
        for sg in (1, -1):
            M.stroke(f"chev{j}{'L' if sg > 0 else 'R'}", [(axis(xc), ring_dir(0, sg)), (axis(xc - .02), ring_dir(45, sg)), (axis(xc - .035), ring_dir(85, sg))], .010, "@spot", "nape", when="spots")
    # the tail: yellow bands right round, narrowing toward the tip
    x = -.21; j = 0
    while x > -1.05:
        for phi in range(-160, 161, 32):
            M.spot(f"tb{j}_{phi + 200}", axis(x), ring_dir(abs(phi), 1 if phi >= 0 else -1), .012 * (tr(x) / .04) ** .5, tr(x) * .45, "@spot", bone_at(x), when="spots", r=tr(x))
        x -= .085 * (tr(x) / .04) ** .3; j += 1
    # the belly's dark bars
    for j, x in enumerate([.22 - .04 * i for i in range(9)]):
        M.spot(f"bb{j}", axis(x), [0, -1, 0], .006, .045, "@bar", bone_at(x), along=(1, 0, 0), r=.06)
    # the head: yellow speckles on the crown
    for j in range(14):
        x = rng.uniform(.49, .58); z = rng.uniform(-.02, .02)
        M.spot(f"hs{j}", [x, .125, z], [0, 1, 0], .0035, .0035, "@spot", "head", when="spots", r=.03)
    out = M.lay(.3)
    e = rays_hits(SP, SH, [[[.475, .118, 0], [.475, .118, .2]]])[0]
    out.append({"id": "ear", "type": "ell", "bone": "head", "op": "sub", "c": [e[0], e[1], e[2] + .002], "r": [.006, .009, .006], "k": .002, "color": "@ear", "mirror": True})
    hits = rays_hits(SP, SH, [[[x, .110, 0], [x, .108, .2]] for x in (.628, .62, .61, .595, .575, .555, .535, .515, .495, .48)])
    pts = [h + [.0016] for h in hits if h]
    out.append({"id": "mouth", "type": "tube", "bone": "head", "op": "paint", "pts": pts, "kc": .0006, "color": "@mouth", "mirror": True})
    nos = rays_hits(SP, SH, [[[.575, .126, 0], [.575, .14, .2]]])[0]
    out.append({"id": "naris", "type": "ell", "bone": "head", "op": "sub", "c": nos, "r": [.004, .0022, .002], "k": .0008, "color": "@mouth", "mirror": True})
    return out

if __name__ == "__main__":
    dump(OUT, d)
    SH += claws(SP, SH, TOES, .016, .001, bend=.25, col="@claw") + markings()
    dump(OUT, d)
    views("monitor", [-1.18, 0, -.25], [.70, .2, .25], [.54, .125, 0], .09)
    print(len(SH), "shapes")
