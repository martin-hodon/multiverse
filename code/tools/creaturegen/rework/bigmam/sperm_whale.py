# THE SPERM WHALE (Physeter macrocephalus), a grown animal, 13 m (2026-11-21, rework/bigmam): what makes it a sperm
# whale -- the ENORMOUS BOX-SHAPED HEAD, a third of the length, its front blunt and squared, flat-topped, the snout
# overhanging the mouth by a metre; under it the NARROW rod-like LOWER JAW, set far back and slung low (white-lipped);
# the single S-shaped BLOWHOLE at the front of the head, to the LEFT; the small eye far back near the mouth's corner;
# small stubby paddle flippers; NO dorsal fin -- a low rounded HUMP two thirds back and a row of KNUCKLES (crenulations)
# behind it to the flukes, a keel under the stock; broad triangular flukes, a straight trailing edge, a deep notch;
# dark slate grey, the belly a shade paler (a `ridges` wrinkle pattern was tried and dropped in review: it read as
# bold rib bands); a faint broad mottle only. Built from scratch on the humpback's/dolphin's plan (sc/sea3/gen: trunk tubes, faired
# fin sheets), the head two rounded boxes.
from bigD_lib import *

L, XS = 13.0, 4.5
X = lambda s: XS - s * L
HZ = 0.32
XT = [X(0.58), X(0.72), X(0.85), X(0.935)]
XH = X(0.2)
PECT = [X(0.33), -0.95, 1.0]
R, bone_x = cet_rig(XH, PECT, XT, HZ, 1.25, 1.1, pect_deg=3.0, degs=(2.5, 5.0, 8.0, 13.0), color="@skin")

# THE BODY behind the head (s, top, bottom, half width): round, deepest about 0.4 back, the back dipping a little
# behind the head; the stock narrowing hard behind the hump, laterally flattened, a keel under it
TS = [(0.08, 0.78, -0.95, 0.72), (0.16, 1.0, -1.12, 0.95), (0.25, 1.08, -1.28, 1.12), (0.33, 1.1, -1.36, 1.25),
      (0.42, 1.12, -1.36, 1.28), (0.5, 1.06, -1.26, 1.18), (0.58, 0.95, -1.1, 1.0), (0.65, 0.83, -0.92, 0.8),
      (0.72, 0.68, -0.72, 0.58), (0.79, 0.53, -0.52, 0.4), (0.85, 0.39, -0.36, 0.26), (0.9, 0.27, -0.23, 0.17),
      (0.935, 0.18, -0.12, 0.12), (0.96, 0.1, -0.04, 0.07)]
ST = [(X(s), t, b, w) for s, t, b, w in TS]
FRAME = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.45}
sh, back, belly, surf_z = trunk(ST, XH, XT, "@skin", k=0.3, step=0.4, ov=0.35)
# (the wrinkles on the body and the front of the stock only: the head smooth, the stock's end and the flukes smooth)
# (2026-11-21 review: the `ridges` pattern read as bold rib bands -- dropped; the body one dark slate mass, a faint mottle only)
sh += keels(bone_x, back, belly, [X(0.8), X(0.86), X(0.91)], [X(0.76), X(0.82), X(0.88)], 0.12, 0.15, "@skin", XT[3] + 0.1)
# the POST-ANAL HUMP: a keel's swelling under the stock
sh.append(S("ell", id="analHump", bone="tail2", c=[X(0.8), belly(X(0.8)) + 0.05, 0], r=[0.8, 0.22, 0.2], k=0.2, color="@skin"))

# THE HEAD: the CASE a rounded box from the blunt square front back past the eye; narrower in front, flat on top, the
# front face a little sloped back at its foot (the snout overhangs the jaw); the rear box wider, blending into the trunk
HB = [S("box", id="caseFront", bone="head", c=[X(0.105), 0.12, 0], r=[1.4, 1.08, 0.82], round=0.62, k=0.3, color="@skin"),
      S("box", id="caseRear", bone="head", c=[X(0.2), 0.02, 0], r=[1.5, 1.15, 1.02], round=0.75, k=0.35, color="@skin"),
      S("ell", id="foreUnder", bone="head", c=[X(0.06), -0.6, 0], r=[0.7, 0.5, 0.66], rot=[0, 0, -18], k=0.25, color="@skin"),
      S("ell", id="cheek", bone="head", c=[X(0.27), -0.75, 0], r=[1.0, 0.6, 1.08], k=0.35, color="@skin")]
sh += HB
# the front's slant under the snout: cut back so the face leans in towards the jaw
sh.append(S("ell", id="chinCut", bone="head", c=[X(0.0) + 0.25, -1.35, 0], r=[0.75, 0.55, 1.2], k=0.25, color="@skin", op="sub"))

# THE LOWER JAW: long, NARROW and rod-like, slung under the head, its tip a metre back from the snout; the lips white
JAW = [[X(0.075), -1.08, 0, 0.17], [X(0.11), -1.18, 0, 0.21], [X(0.16), -1.26, 0, 0.24], [X(0.21), -1.3, 0, 0.27], [X(0.255), -1.3, 0, 0.3]]
sh.append(S("tube", id="jaw", bone="head", pts=JAW, k=0.08, color="@skin"))
sh.append(paint("jawWhite", [X(0.115), -1.2, 0], [0.75, 0.2, 0.26], "@lip", k=0.05, mirror=False, bone="head"))
sh.append(paint("lipWhite", [X(0.1), -0.95, 0.35], [0.9, 0.09, 0.15], "@lip", k=0.06, rot=[0, 0, -8], bone="head"))
# the groove the jaw lies in: a dark line along each side of the jaw (the mouth)
sh.append(paint("mouth", [X(0.18), -1.16, 0.24], [1.05, 0.03, 0.08], "@dark", k=0.02, kc=0.03, rot=[0, 0, -4], bone="head"))
# the THROAT GROOVES: a few short creases under the throat behind the jaw
for i, z in enumerate([0.25, 0.55]):
    sh.append(paint(f"throatG{i}", [X(0.29), -1.3, z], [0.5, 0.04, 0.03], "@dark", k=0.02, kc=0.03, bone="head"))

# the single S-shaped BLOWHOLE: at the front of the head, on its LEFT (z +)
sh.append(S("ell", id="blow", bone="head", c=[X(0.012), 1.2, 0.3], r=[0.2, 0.08, 0.045], rot=[0, 40, 0], k=0.03, color="@dark", op="sub"))
sh.append(S("ell", id="blow2", bone="head", c=[X(0.02), 1.2, 0.2], r=[0.12, 0.07, 0.04], rot=[0, -20, 0], k=0.03, color="@dark", op="sub"))

# THE HUMP (no fin): low, rounded-triangular, two thirds back; behind it the KNUCKLES to the flukes
xh = X(0.635)
sh.append(S("ell", id="hump", bone=bone_x(xh), c=[xh, back(xh) - 0.05, 0], r=[0.75, 0.33, 0.25], k=0.25, color="@skin"))
sh.append(S("ell", id="humpPeak", bone=bone_x(xh - 0.25), c=[xh - 0.25, back(xh - 0.25) + 0.12, 0], r=[0.35, 0.2, 0.16], k=0.15, color="@skin"))
for i, s in enumerate([0.7, 0.735, 0.77, 0.8, 0.83, 0.86]):
    x = X(s)
    sh.append(S("ell", id=f"knuckle{i}", bone=bone_x(x), c=[x, back(x) - 0.02, 0], r=[0.2, 0.1, 0.09 - 0.008 * i], k=0.07, color="@skin"))

# THE FLIPPERS: small (1.5 m), stubby rounded paddles, set low just behind the head
sd = norm([-0.45, -0.5, 0.74]); cdir = [1.0, -0.1, 0.15]
chord = lambda t: 0.75 * (1 - 0.3 * t) * (1 if t < 0.6 else math.sqrt(max(0.0, 1 - ((t - 0.6) / 0.4) ** 2)) * 0.9 + 0.1)
root = [PECT[0] + 0.1, PECT[1], surf_z(PECT[0] + 0.1, PECT[1]) - 0.15]
sh.append(flipper_sheet("pect", "pectL", root, sd, cdir, 1.5, chord, 0.2, "@skin", le_off=lambda t: 0.08 * math.sin(math.pi * t),
                        sweep=lambda t: 0.15 * t * t, sink=0.15, fair={"r": 0.14}, n=96, m=40))

# THE FLUKES: 4 m across, broad and TRIANGULAR, the trailing edge nearly straight, a DEEP notch
SP = 2.0
fl_le = lambda z: X(0.93) - 1.0 * (z / SP) ** 1.3 + 0.3 * math.exp(-z / 0.12)
fl_te = lambda z: X(1.0) + 0.4 * math.exp(-z / 0.18) - 0.12 * (z / SP) + 0.05 * math.sin(math.pi * min(1.0, z / SP))
sh.append(fluke_sheet2("flukes", "fluke", fl_le, fl_te, lambda z: 0.05 - 0.08 * (z / SP) ** 2, SP, (fl_te(SP) - 0.1, SP + 0.02), X(0.93) + 0.1, 0.12,
                       0.22, "@skin", n=72, rows=8, nz=18, fair={"r": 0.2}, swell=[0.25, 0.6]))

# THE COLOURS: dark grey-brown, a shade paler on the belly; white about the mouth; scattered pale scars on the head
# (the squids' sucker rings and the bulls' tooth rakes)
import random
rng = random.Random(11)
for i in range(5):
    x = X(rng.uniform(0.02, 0.2)); y = rng.uniform(-0.3, 0.8)
    sh.append(paint(f"scar{i}", [x, y, 0.9], [rng.uniform(0.25, 0.45), 0.018, 0.2], "@scar", k=0.012, kc=0.02, rot=[0, 0, rng.uniform(-30, 30)], bone="head"))
wet(sh, 0.12)

d = {
    "name": "sperm-whale",
    "_about": "THE SPERM WHALE (2026-11-21, code/tools/creaturegen/rework/bigmam/sperm_whale.py, built from scratch on the humpback's/dolphin's plan): 13 m -- the ENORMOUS BOX-SHAPED HEAD a third of the length (two rounded boxes: the front blunt and squared, flat-topped, the snout overhanging the mouth), the NARROW rod-like LOWER JAW slung under it, white-lipped, its tip a metre back; the single S-shaped BLOWHOLE at the head's front, to the left; the small eye far back by the mouth's corner; small stubby paddle flippers; no dorsal fin but a low rounded HUMP two thirds back and a row of KNUCKLES behind it, the post-anal keel under the stock; broad triangular flukes with a straight trailing edge and a deep notch. Dark slate grey, the belly a shade paler, pale scars on the head; the skin a faint mottle (the `ridges` wrinkles were tried and dropped: they read as bold rib bands). Coats: slate grey, brown-grey, a pale old bull. A swimmer (`fly`); its tail pitches. Written whole by its script.",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [3, 8], "speed": [1.4, 2.2], "hz": HZ}},
    "colors": {"skin": "#3f4347", "lip": "#e6e2dc", "dark": "#24201e", "scar": "#6e6662"},
    "coats": [{"name": "slate grey"}, {"name": "slate grey"}, {"name": "brown-grey", "skin": "#4a4442"},
              {"name": "old bull", "scale": 1.2, "skin": "#5a5450", "scar": "#8a827a"}],
    "parts": R.parts,
    "sculpt": {
        "keep": [],
        "mottle": {"amount": 0.08, "scale": 2.5},
        "shade": {"back": "#383c40", "belly": "#5c6064", "k": 0.5, "at": -0.6, "mode": "mix", "on": "@skin", "tol": 0.2},
        "mesh": {"cell": 0.06, "tris": [14000, 4000], "focus": {"head": 2}, "far": 40},
        "shape": sh,
        "eyes": {"at": [X(0.255), -0.88, 1.12], "from": [X(0.255), -0.88, 0], "r": 0.055, "color": "#060606", "iris": "#2a1c12", "pupil": "round", "lid": False, "sink": 0.4, "socket": 1.05, "bone": "head"},
    },
}
save("sea/sperm-whale", d)
if "--shot" in sys.argv: shot("creatures/sea/sperm-whale", "sperm-whale")
