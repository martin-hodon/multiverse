# anole.py (2026-12-21, rework/living3/) -- writes assets/creatures/others/anole.json: the GREEN ANOLE, Anolis
# carolinensis, 20 cm, the tail ~two thirds of it. On the herps' lizard plan (herps/lizlib.py + hlib.py: the wall
# lizard's parts rig, limbs, toes, claws), imported, not copied -- the skink's (rework/herps/skink.py) layout, its own
# proportions. What makes it an anole: SLIM and a little flattened from the sides, held HIGH on long slender legs; a
# LONG POINTED wedge HEAD, flat on top, a ridge from each eye to the snout; long thin toes with WIDENED ADHESIVE PADS
# under their middles; a long whip TAIL; bright LEAF-GREEN all over, the belly and lips paler, a pale line along the
# jaw; the male's PINK DEWLAP, a thin fan of skin unfolded under the throat (param dewlap). Coats: green, brown (it
# turns brown when cold or stressed), and the female (no dewlap, a pale dorsal stripe). A quick scurry, head-bobs.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "herps"))
from l3lib import check, shot, index, face
from lizlib import *   # noqa: F401,F403  (hlib: rig, limb_shapes, digit, claws, sweep_tail, Shapes, interp, dump, ...)

SP = "others/anole"; OUT = SP + ".json"
Y0 = .0088
B = [-.006, Y0, 0]; C = [.020, Y0 + .0004, 0]; N = [.033, Y0 + .0012, 0]; HD = [.039, Y0 + .0020, 0]
TX = [-.022, -.052, -.086, -.118]; TIP = -.142
RT = [(-.012, .0040), (-.02, .0036), (-.035, .0029), (-.05, .0023), (-.07, .0017), (-.09, .0012), (-.11, .0008), (-.125, .0005), (TIP, .0002)]
YT = [(-.012, Y0 - .0004), (-.03, .0060), (-.05, .0034), (-.07, .0022)]
tr = lambda x: interp(RT, x)
ty = lambda x: interp(YT, x) if x >= -.07 else tr(x) + .0003
# long slender legs, the elbows and knees up and out, the feet well out to the side
FS, FE, FW = [.026, .0080, .0038], [.022, .0068, .0105], [.028, .0012, .0128]
HH, HK, HA = [-.004, .0078, .0040], [.004, .0080, .0128], [-.006, .0012, .0160]
HAND = nrm([math.cos(math.radians(30)), 0, math.sin(math.radians(30))])
FOOT = nrm([math.cos(math.radians(45)), 0, math.sin(math.radians(45))])
parts = rig(B, C, N, HD, TX, TIP, ty, tr, (FS, FE, FW, HH, HK, HA, (.0013, .0010, .0008), (.0017, .0012, .0009)),
            body_r=.0045, sw=9, speed=1.3, tail_deg=(9, 11, 13, 15), swing=28, lift=14, head_dir=(.018, .0005))
SH = Shapes(); S = SH.S
FR = {"pat": "rowscales", "frame": frame([0, Y0, 0], .008)}
HF = {"pat": "rowscales", "frame": frame([.05, Y0, 0], .005)}
W = .3
H = "head"
# ---- the head: a long pointed wedge, flat on top, the snout drawn out; the canthal ridge eye to nostril
S("headM", type="ell", bone=H, c=[.0465, .0112, 0], r=[.0105, .0040, .0045], k=.0012, color="@head", wet=W, **HF)
S("snout", type="ell", bone=H, c=[.0575, .0102, 0], r=[.0085, .0023, .0026], rot=[0, 0, -4], k=.0012, color="@head", wet=W, **HF)
S("snoutTip", type="ell", bone=H, c=[.0640, .0098, 0], r=[.0022, .0012, .0013], k=.0008, color="@head", wet=W)
S("jowl", type="ell", bone=H, c=[.0425, .0100, .0022], r=[.0060, .0036, .0026], k=.0014, color="@head", wet=W, mirror=True, **HF)
S("chin", type="ell", bone=H, c=[.0500, .0081, 0], r=[.0120, .0014, .0034], k=.0012, color="@lip", wet=W)
S("cutTop", type="box", bone=H, op="sub", c=[.052, .0166, 0], r=[.016, .0022, .008], rot=[0, 0, -6], k=.0005, color="@head")
S("ridge", type="ell", bone=H, c=[.0545, .0121, .0019], r=[.0070, .0005, .0006], rot=[0, -9, -5], k=.0004, color="@head", wet=W, mirror=True)
S("brow", type="ell", bone=H, c=[.0495, .0129, .0026], r=[.0028, .0008, .0012], k=.0005, color="@head", wet=W, mirror=True)
S("lipLine", type="ell", bone=H, op="paint", c=[.052, .0090, .0030], r=[.011, .0006, .0012], rot=[0, -10, -3], kc=.0004, color="@lip", mirror=True)
# ---- the neck, the slim trunk (deeper than wide), the pale belly; the tail root
S("neck", type="ell", bone="nape", c=[.034, Y0 + .0012, 0], r=[.008, .0042, .0038], k=.002, color="@back", wet=W, **FR)
S("trunkF", type="ell", bone="chest", c=[.022, Y0 + .0004, 0], r=[.015, .0048, .0042], k=.002, color="@back", wet=W, **FR)
S("trunkM", type="ell", c=[.006, Y0, 0], r=[.018, .0050, .0044], k=.002, color="@back", wet=W, **FR)
S("trunkR", type="ell", c=[-.008, Y0 - .0002, 0], r=[.010, .0044, .0040], k=.002, color="@back", wet=W, **FR)
S("belly", type="ell", c=[.010, Y0 - .0026, 0], r=[.030, .0022, .0036], k=.0016, color="@belly", wet=W)
S("throat", type="ell", bone="nape", c=[.037, Y0 - .0012, 0], r=[.008, .0018, .0030], k=.0014, color="@belly", wet=W)
S("tailRoot", type="ell", c=[-.016, Y0 - .0006, 0], r=[.009, .0040, .0036], k=.002, color="@back", wet=W, **FR)
sweep_tail(S, -.014, TIP, ty, tr, "@back", k=.0012, n=24, pat="rowscales", r_frame=.005, end="point", wet=W)
# the female's pale dorsal stripe (a coat param)
for i, x in enumerate((.03, .018, .006, -.006, -.018)):
    q = S(f"dorsal{i}", type="ell", op="paint", c=[x, Y0 + .0048, 0], r=[.0075, .0008, .0010], kc=.0005, color="@stripe")
SH[-5:] = [dict(s, when="stripe") for s in SH[-5:]]
# ---- the male's DEWLAP: a thin fan of pink skin unfolded under the throat, a paler rim, scale rows across it
q = S("dewlap", type="ell", bone="nape", c=[.0415, .0046, 0], r=[.0098, .0042, .00045], rot=[0, 0, 8], k=.0010, color="@dewlap", wet=.35)
q2 = S("dewlapRim", type="ell", bone="nape", op="paint", c=[.0415, .0010, 0], r=[.0096, .0012, .002], rot=[0, 0, 8], kc=.0006, color="@dewlapRim")
SH[-2:] = [dict(s, when="dewlap") for s in SH[-2:]]
for i, dx in enumerate((-.004, -.0015, .0012, .004)):
    SH.append({"id": f"dewlapRow{i}", "type": "ell", "bone": "nape", "op": "paint", "c": [.0415 + dx * 1.2, .0042, 0], "r": [.0004, .0034, .002],
               "rot": [0, 0, 8], "kc": .0002, "color": "@dewlapRow", "when": "dewlap"})
# ---- long slender legs; long thin toes with widened pads under their middles
limb_shapes(S, "legFLu", "legFLl", [.026, .0080, .0034], FE, FW, .0014, .0011, .0009, .0007, k=.0009, wet=W)
limb_shapes(S, "legHLu", "legHLl", [-.004, .0078, .0036], HK, HA, .0018, .0013, .0010, .0008, k=.0010, wet=W)
PALM = [FW[0] + HAND[0] * .001, .0008, FW[2] + HAND[2] * .001]
SOLE = [HA[0] + FOOT[0] * .0018, .0008, HA[2] + FOOT[2] * .0018]
S("palm", type="ell", bone="legFLl", c=PALM, r=[.0015, .0005, .0011], rot=[0, -30, 0], k=.0005, color="@limb", mirror=True)
S("sole", type="ell", bone="legHLl", c=SOLE, r=[.0026, .0005, .0012], rot=[0, -45, 0], k=.0005, color="@limb", mirror=True)
TOES = []
def toe(id_, bone, base, d, L):
    t = digit(S, id_, bone, base, d, L, .00026, .0008, .00025)
    pc = add(base, d, L * .62)
    S(id_ + "Pad", type="ell", bone=bone, c=[pc[0], .00045, pc[2]], r=[L * .22, .00032, .00062], rot=[0, -math.degrees(math.atan2(d[2], d[0])), 0],
      k=.0002, color="@pad", mirror=True)
    return t
for i, (ang, m, L) in enumerate([(-60, .0009, .0020), (-30, .0012, .0030), (-5, .0014, .0036), (20, .0012, .0036), (55, .0009, .0024)]):
    TOES.append(toe(f"finger{i + 1}", "legFLl", add(PALM, roty(HAND, ang), m), roty(HAND, ang), L))
for i, (ang, m, L) in enumerate([(-42, .0018, .0026), (-22, .0022, .0040), (-6, .0025, .0054), (10, .0024, .0068), (62, .0011, .0036)]):
    TOES.append(toe(f"toe{i + 1}", "legHLl", add(SOLE, roty(FOOT, ang), m), roty(FOOT, ang), L))

EYE = {"at": [.0498, .0118, .0034], "from": [.0498, .0115, 0], "r": .0014, "color": "@eyeDark", "iris": "@eye", "pupil": "round", "lid": "@lid",
       "sink": .5, "socket": 1.15}
COLORS = {"back": "#3fa83a", "head": "#44ae3c", "belly": "#cfe6b0", "lip": "#d8ecc0", "limb": "#3c9e36", "toe": "#3a9634", "pad": "#8aa070",
          "stripe": "#c8dca0", "claw": "#3a3426", "dewlap": "#f0588a", "dewlapRim": "#f6a0b8", "dewlapRow": "#dc4878",
          "eye": "#4a3a20", "eyeDark": "#0c0806", "lid": "#5aa84a", "mouth": "#2a1e16"}
BROWN = {"back": "#6a5236", "head": "#6e5638", "limb": "#62492e", "toe": "#5a4430", "lid": "#7a6040", "belly": "#cdbf9e", "lip": "#d4c6a4"}
d = {"name": "anole",
     "_about": "SCULPTED (2026-12-21, code/tools/creaturegen/rework/living3/anole.py, on herps/lizlib.py + hlib.py, the skink's layout): the GREEN "
               "ANOLE, Anolis carolinensis, 20 cm, the tail about two thirds of it. Slim, a little flattened from the sides, held high on "
               "long slender legs; a LONG POINTED wedge head, flat on top, a ridge from each eye to the snout, a pale line along the jaw; "
               "long thin toes with widened adhesive pads; a long whip tail. Bright leaf-green above, the belly and lips paler. The male's "
               "PINK DEWLAP unfolded under the throat (param dewlap) with a paler rim and rows of scales across it. Coats: green, brown (cold "
               "or stressed), female (smaller, no dewlap, a pale dorsal stripe). Region: none of the game's (the south-eastern USA and the "
               "Caribbean); introduced to Hawaii and Japan's Ogasawara islands.",
     "kind": "parts",
     "flags": {"print": "none", "legLen": .008, "shy": 3},
     "colors": COLORS,
     "params": {"dewlap": True, "stripe": False},
     "coats": [{"name": "green"}, {"name": "green"}, {"name": "brown", "colors": BROWN},
               {"name": "female", "scale": .8, "params": {"dewlap": False, "stripe": True}}],
     "variants": {"female": {"scale": .8, "params": {"dewlap": False, "stripe": True}}, "brown": {"colors": BROWN}},
     "parts": parts,
     "sculpt": {"keep": [], "paint": .2, "patScale": .4,
                "mesh": {"cell": .0003, "tris": [9000, 2600], "anchor": 0, "symmetric": True, "focus": {"head": 3, "nape": 2, "legFLl": 2, "legHLl": 2}},
                "shape": SH, "eyes": EYE}}

if __name__ == "__main__":
    dump(OUT, d)
    index("creatures/" + SP, "creatures/others/")
    SH += claws(SP, SH, TOES, .0008, .0001, bend=.2)
    dump(OUT, d)
    print(len(SH), "shapes")
    check("creatures/" + SP)
    if "--shot" in sys.argv:
        face("creatures/" + SP, "anole", .052, .011, .06, views="side,q,top", look=(1.4, .5, 1.3), side=(.25, .25, 2.2))
