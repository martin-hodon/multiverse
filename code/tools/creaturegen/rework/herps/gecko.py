# gecko.py (2026-11-21) -- writes assets/creatures/others/gecko.json: the MOORISH (common wall) GECKO, Tarentola mauritanica,
# 15 cm, the tail half of it (coats: a Tokay, a Mediterranean house gecko). Run: python3 code/tools/creaturegen/rework/herps/gecko.py
# (two passes: the body bare, probed, then the toe pads' lamellae, the ear holes and the markings laid on it).
# What makes it a gecko: a BIG FLAT TRIANGULAR HEAD on a distinct neck; HUGE LIDLESS EYES (a clear spectacle over them,
# the pupil a vertical slit), no eyelids, no brow; a flat broad trunk sprawled low, its back studded with rows of
# TUBERCLES (`osteoderms`); the toes flattened into BROAD ADHESIVE PADS (lamellae beneath), splayed; a PLUMP tail, thick
# and soft, tapering only toward its end, ringed with tubercles. Sandy grey with dark crossbands.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lizlib import *

SP = "others/gecko"; OUT = SP + ".json"
Y0 = .0072
B = [-.008, Y0, 0]; C = [.012, Y0, 0]; N = [.028, Y0 + .0004, 0]; HD = [.034, Y0 + .0008, 0]
TX = [-.020, -.038, -.056, -.074]; TIP = -.094
RT = [(-.016, .0062), (-.026, .0060), (-.040, .0055), (-.055, .0046), (-.068, .0036), (-.080, .0024), (-.088, .0015), (-.092, .0009), (TIP, .0004)]
YT = [(-.016, .0068), (-.030, .0058), (-.045, .0050)]
tr = lambda x: interp(RT, x)
ty = lambda x: interp(YT, x) if x >= -.045 else tr(x) * .85 + .0003
FS, FE, FW = [.024, .0072, .0060], [.022, .0076, .0140], [.027, .0012, .0175]
HH, HK, HA = [-.010, .0068, .0062], [-.004, .0074, .0150], [-.012, .0012, .0190]
HAND = nrm([math.cos(math.radians(30)), 0, math.sin(math.radians(30))])
FOOT = nrm([math.cos(math.radians(45)), 0, math.sin(math.radians(45))])
parts = rig(B, C, N, HD, TX, TIP, ty, tr, (FS, FE, FW, HH, HK, HA, (.0019, .0015, .0011), (.0023, .0017, .0012)),
            body_r=.0065, sw=9, speed=1.0, tail_deg=(7, 9, 11, 13), swing=30, lift=14, head_dir=(.02, -.001))
SH = Shapes(); S = SH.S
TU = {"pat": "osteoderms", "frame": frame([0, Y0, 0], .012)}
FR = {"pat": "scales", "frame": frame([0, Y0, 0], .009)}
HF = {"pat": "scales", "frame": frame([.045, Y0, 0], .006)}
H = "head"
# ---- the head: broad, flat, triangular; the jowls wide behind the eyes, the snout rounded; eyes in big bulging sockets
S("headM", type="ell", bone=H, c=[.0435, .0080, 0], r=[.0115, .0042, .0078], k=.0012, color="@head", **HF)
S("jowl", type="ell", bone=H, c=[.0375, .0072, .0045], r=[.0060, .0040, .0042], k=.0016, color="@head", mirror=True, **HF)
S("snout", type="ell", bone=H, c=[.0505, .0074, 0], r=[.0065, .0030, .0052], k=.0014, color="@head", **HF)
S("orbit", type="ell", bone=H, c=[.0455, .0092, .0050], r=[.0040, .0030, .0030], k=.0012, color="@head", mirror=True, **HF)
S("chin", type="ell", bone=H, c=[.0430, .0050, 0], r=[.0110, .0020, .0068], k=.0012, color="@chin")
S("cutTop", type="box", bone=H, op="sub", c=[.044, .0142, 0], r=[.016, .0022, .004], k=.0012, color="@head")
# ---- the neck (distinct, narrower than the head), the trunk broad and flat, the belly flat
S("neck", type="ell", bone="nape", c=[.029, Y0 + .0004, 0], r=[.0075, .0042, .0058], k=.002, color="@back", **FR)
S("trunkF", type="ell", bone="chest", c=[.016, Y0, 0], r=[.014, .0046, .0080], k=.0022, color="@back", **TU)
S("trunkM", type="ell", c=[.000, Y0, 0], r=[.018, .0050, .0090], k=.0022, color="@back", **TU)
S("trunkR", type="ell", c=[-.012, Y0, 0], r=[.010, .0046, .0076], k=.0022, color="@back", **TU)
S("belly", type="ell", c=[.003, Y0 - .0026, 0], r=[.026, .0026, .0085], k=.0016, color="@belly")
S("tailRoot", type="ell", c=[-.020, Y0 - .0004, 0], r=[.008, .0050, .0064], k=.002, color="@back", **TU)
sweep_tail(S, -.016, TIP, ty, tr, "@back", k=.0016, n=20, pat="osteoderms", r_frame=.008, end=None, aspect=.78)
# ---- legs: sprawled, the elbows and knees high; the feet broad
limb_shapes(S, "legFLu", "legFLl", [.023, .0070, .0050], FE, FW, .0019, .0015, .0012, .0010, k=.0011)
limb_shapes(S, "legHLu", "legHLl", [-.010, .0066, .0052], HK, HA, .0025, .0017, .0013, .0011, k=.0013)
S("thigh", type="ell", bone="legHLu", c=lerp([-.010, .0068, .0062], HK, .4), r=[.0034, .0024, .0040], rot=[0, -25, 0], k=.001, color="@limb", mirror=True)
PALM = [FW[0] + HAND[0] * .0012, .0010, FW[2] + HAND[2] * .0012]
SOLE = [HA[0] + FOOT[0] * .0018, .0010, HA[2] + FOOT[2] * .0018]
S("palm", type="ell", bone="legFLl", c=PALM, r=[.0020, .0007, .0018], rot=[0, -30, 0], k=.0007, color="@limb", mirror=True)
S("sole", type="ell", bone="legHLl", c=SOLE, r=[.0026, .0007, .0021], rot=[0, -45, 0], k=.0007, color="@limb", mirror=True)
# ---- the toes: short, splayed wide, each ending in a broad flat ADHESIVE PAD (a spatula wider than the toe)
PADS = []
def toe(id_, bone, base, dvec, L, r0, pw):
    digit(S, id_, bone, base, dvec, L, r0, .0010, .0006)
    tip = add(base, dvec, L * .78)
    ang = math.degrees(math.atan2(dvec[2], dvec[0]))
    S(id_ + "Pad", type="ell", bone=bone, c=[tip[0], .0006, tip[2]], r=[L * .36, .00045, pw], rot=[0, -ang, 0], k=.0004, color="@pad", mirror=True)
    PADS.append((id_, bone, [tip[0], .0006, tip[2]], dvec, L, pw))
for i, (ang, m, L) in enumerate([(-75, .0012, .0026), (-38, .0015, .0034), (-2, .0017, .0037), (34, .0015, .0036), (72, .0012, .0028)]):
    toe(f"finger{i + 1}", "legFLl", add(PALM, roty(HAND, ang), m), roty(HAND, ang), L, .00042, .0011)
for i, (ang, m, L) in enumerate([(-70, .0015, .0030), (-35, .0019, .0040), (-3, .0021, .0045), (30, .0019, .0045), (68, .0015, .0036)]):
    toe(f"toe{i + 1}", "legHLl", add(SOLE, roty(FOOT, ang), m), roty(FOOT, ang), L, .00046, .0012)

EYE = {"at": [.0458, .0098, .0071], "from": [.0450, .0092, 0], "r": .0030, "color": "@eyeDark", "iris": "@eye", "pupil": "slit", "lid": "@head", "sink": .42, "socket": 1.0}
COLORS = {"back": "#a49a86", "head": "#9e9480", "chin": "#e4dccb", "belly": "#e8e0d0", "limb": "#9c927e", "toe": "#a49a86", "pad": "#c8bea8",
          "band": "#5a5246", "tub": "#d8d0bc", "spot": "#e08040", "mouth": "#3a3028", "ear": "#2a221c", "eye": "#b8a88a", "eyeDark": "#141210"}
TOKAY = {"back": "#7a8aa0", "head": "#74849a", "limb": "#768698", "toe": "#7a8aa0", "pad": "#b8c0c8", "band": "#7a8aa0", "tub": "#a8c0d0",
         "spot": "#e0602a", "chin": "#d8dce0", "belly": "#d8dce0", "eye": "#d0a040"}
HOUSE = {"back": "#d8c0aa", "head": "#d2baa4", "limb": "#d4bca6", "toe": "#d8c0aa", "pad": "#e8dcd0", "band": "#a88a72", "tub": "#f0e2d4", "chin": "#f2eadc", "belly": "#f2eadc", "eye": "#b8a080"}
d = {"name": "gecko",
     "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/herps/gecko.py): the MOORISH GECKO, Tarentola mauritanica, 15 cm, the tail "
               "half of it. A BIG FLAT TRIANGULAR HEAD, wide at the jowls, on a distinct neck; HUGE LIDLESS EYES under their clear "
               "spectacle, the pupil a vertical slit; a flat broad trunk sprawled low, the elbows and knees held high, the back studded "
               "with rows of TUBERCLES (`osteoderms`); short splayed toes each ending in a BROAD ADHESIVE PAD (a flat spatula, pale "
               "lamellae beneath); a PLUMP tail, thick and soft nearly to its end, ringed with tubercles. Sandy grey with broad dark "
               "crossbands over the back and rings on the tail, pale tubercles. Coats: Moorish, Tokay (Gekko gecko: blue-grey with "
               "orange spots, x2), Mediterranean house gecko (pale pinkish, .7).",
     "kind": "parts",
     "flags": {"print": "none", "legLen": .007, "shy": 3},
     "colors": COLORS,
     "params": {"bands": True, "tokay": False},
     "coats": [{"name": "Moorish"}, {"name": "Tokay", "scale": 2.0, "params": {"bands": False, "tokay": True}, "colors": TOKAY},
               {"name": "house gecko", "scale": .7, "colors": HOUSE}],
     "variants": {"Tokay": {"scale": 2.0, "params": {"bands": False, "tokay": True}, "colors": TOKAY}, "house gecko": {"scale": .7, "colors": HOUSE}},
     "parts": parts,
     "sculpt": {"keep": [], "paint": .2, "patScale": .4,
                "mesh": {"cell": 0.00048, "tris": [10000, 2800], "anchor": 0, "symmetric": True, "focus": {"head": 3, "legFLl": 2.5, "legHLl": 2.5}},
                "shape": SH, "eyes": EYE}}

def bone_at(x):
    if x > .034: return "head"
    if x > .028: return "nape"
    if x > .012: return "chest"
    if x > TX[0]: return "body"
    return "caud" + str(1 + sum(1 for t in TX[1:] if x < t))
def axis(x):
    if x > .030: return [x, Y0 + .0008, 0]
    if x > -.016: return [x, Y0, 0]
    return [x, ty(x), 0]

def markings():
    M = Marks(SP, SH, axis=axis); rng = random.Random(6)
    # the Moorish: dark crossbands over the back, ragged, with pale tubercles in them; rings round the tail
    for j, xc in enumerate((.025, .012, -.001, -.013)):
        for phi in range(-70, 71, 14):
            x = xc + rng.uniform(-.0012, .0012)
            M.spot(f"band{j}_{phi + 100}", axis(x), ring_dir(abs(phi), 1 if phi >= 0 else -1), .0024 * rng.uniform(.8, 1.2), .0022, "@band", bone_at(x), when="bands")
    for j, x in enumerate((-.026, -.038, -.050, -.062, -.073, -.083)):
        for phi in range(-150, 151, 30):
            M.spot(f"tband{j}_{phi + 200}", axis(x), ring_dir(abs(phi), 1 if phi >= 0 else -1), .0018, tr(x) * .7, "@band", bone_at(x), when="bands", r=tr(x))
    # pale tubercles scattered over the back
    for j in range(40):
        x = rng.uniform(-.016, .028); phi = rng.uniform(-75, 75)
        M.spot(f"tub{j}", axis(x), ring_dir(abs(phi), 1 if phi >= 0 else -1), .0007, .0007, "@tub", bone_at(x))
    # the Tokay: orange spots and pale blue ones over the back, the head and the tail
    for j in range(55):
        x = rng.uniform(-.085, .045); phi = rng.uniform(-100, 100)
        if x < -.016: phi = rng.uniform(-150, 150)
        M.spot(f"tok{j}", axis(x), ring_dir(abs(phi), 1 if phi >= 0 else -1), .0013, .0012, "@spot" if j % 3 else "@tub", bone_at(x), when="tokay", r=.006)
    # the dark stripe from the eye back to the ear
    for sg in (1, -1):
        M.stroke("eyestripe" + ("L" if sg > 0 else "R"), [([x, .0085, 0], [0, .1, sg]) for x in (.042, .039, .036, .033)], .0012, "@band", "head")
    out = M.lay(.05)
    e = rays_hits(SP, SH, [[[.0335, .0080, 0], [.0335, .0080, .03]]])[0]
    out.append({"id": "ear", "type": "ell", "bone": "head", "op": "sub", "c": [e[0], e[1], e[2] + .0003], "r": [.0006, .0010, .0006], "k": .0002, "color": "@ear", "mirror": True})
    # the mouth line, carved thin
    hits = rays_hits(SP, SH, [[[x, .0062, 0], [x, .0062 - .001, .03]] for x in (.0565, .055, .053, .050, .047, .044, .041, .038, .036)])
    pts = [h + [.00028] for h in hits if h]
    out.append({"id": "mouth", "type": "tube", "bone": "head", "op": "paint", "pts": pts, "kc": .0001, "color": "@mouth", "mirror": True})
    return out

if __name__ == "__main__":
    dump(OUT, d)
    SH += markings()
    dump(OUT, d)
    views("gecko", [-.095, 0, -.025], [.058, .016, .025], [.045, .009, 0], .011)
    print(len(SH), "shapes")
