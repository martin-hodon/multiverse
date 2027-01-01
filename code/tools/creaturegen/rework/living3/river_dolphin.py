# THE AMAZON RIVER DOLPHIN, the BOTO (Inia geoffrensis), a grown male 2.3 m (2026-12-21, rework/living3/river_dolphin.py --
# written whole by it): on the porpoise's plan (rework/bigmam/porpoise.py over bigD_lib / sc/sea3/gen/cetlib.py,
# imported) and made a boto -- what tells it from a sea dolphin: a LONG THIN BEAK (a sixth of the length, slightly
# down-curved, the teeth showing along the gum), a BULGING round MELON set off steeply above it, small eyes set above
# the mouth's corner, a FLEXIBLE NECK (the neck vertebrae unfused: a visible waist behind the head, the head turning),
# NO true dorsal fin -- a LOW LONG RIDGE along the back's hinder half; big broad PADDLE flippers (it sculls among
# flooded trees); broad flukes. PINK (the adult males brightest, the colour of scar tissue and blood under thin skin),
# greyer on the back; the young grey. Coats: pink male, pink-grey, grey young (`young`, .55).
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bigmam"))
from bigD_lib import *          # noqa: F401,F403 (cet_rig, trunk, keels, paint, wet, S, dorsal_sheet, flipper_sheet, fluke_sheet2, write_to)
sys.path.insert(0, HERE)
from l3lib import index, check, shot, face   # noqa: E402

HZ = 1.0
XH, XNECK = 0.62, 0.42
XT = [-0.3, -0.6, -0.84, -0.98]
PECT = [0.3, -0.12, 0.115]
R, bone_x = cet_rig(XH, PECT, XT, HZ, 0.2, 0.13, neck=XNECK, head_deg=14.0, pect_deg=8.0)

# THE BODY (x, top, bottom, half width): the beak a thin tube, the melon rising steeply behind it, a waist at the neck
ST = [(1.23, -0.045, -0.07, 0.014), (1.19, -0.032, -0.082, 0.022), (1.1, -0.022, -0.09, 0.027), (1.0, -0.014, -0.097, 0.031),
      (0.92, -0.004, -0.104, 0.037), (0.865, 0.022, -0.114, 0.052), (0.81, 0.085, -0.126, 0.076), (0.75, 0.122, -0.137, 0.096),
      (0.68, 0.14, -0.147, 0.11), (0.6, 0.136, -0.153, 0.114), (0.52, 0.128, -0.158, 0.11), (0.44, 0.14, -0.168, 0.125),
      (0.3, 0.178, -0.19, 0.158), (0.12, 0.205, -0.205, 0.18), (-0.08, 0.205, -0.2, 0.178), (-0.26, 0.185, -0.176, 0.158),
      (-0.44, 0.155, -0.142, 0.128), (-0.6, 0.118, -0.102, 0.09), (-0.76, 0.083, -0.064, 0.056), (-0.88, 0.058, -0.034, 0.036),
      (-0.97, 0.043, -0.014, 0.026), (-1.03, 0.033, -0.002, 0.018), (-1.07, 0.025, 0.006, 0.01)]
sh, back, belly, surf_z = trunk(ST, XH, XT, "@skin", k=0.035, step=0.04, ov=0.04, neck=XNECK)
sh += keels(bone_x, back, belly, [-0.62, -0.76, -0.88], [-0.7, -0.82, -0.92], 0.016, 0.02, "@skin", XT[3] + 0.02)

# THE HEAD: the melon a round swelling above the beak's root; the beak's lower jaw a shade longer; the MOUTH a long straight
# line down the beak to its corner below the eye; a row of conical TEETH showing along it (the boto's teeth often show)
sh += [S("ell", id="melon", bone="head", c=[0.74, 0.07, 0], r=[0.1, 0.075, 0.085], k=0.05, color="@skin"),
       S("ell", id="chin", bone="head", c=[0.95, -0.085, 0], r=[0.2, 0.022, 0.028], k=0.03, color="@skin")]
LIP = [(1.21, -0.06), (1.12, -0.064), (1.0, -0.068), (0.9, -0.074), (0.83, -0.082), (0.78, -0.086)]
sh += [S("tube", id="mouth", bone="head", pts=[[x, y, surf_z(x, y) + 0.001, 0.0035] for x, y in LIP], k=0.003, kc=0.002,
         color="@dark", op="paint", mirror=True)]
for i in range(9):
    x = 1.17 - i * 0.04; y = -0.066 - 0.0015 * i
    sh.append(S("ell", id=f"tooth{i}", bone="head", c=[x, y, surf_z(x, y) - 0.002], r=[0.005, 0.007, 0.004], k=0.002, kc=0.001,
                color="@tooth", mirror=True))
BX = 0.56
sh += [S("ell", id="blow", bone="head", c=[BX, back(BX) + 0.002, 0], r=[0.008, 0.012, 0.024], k=0.005, color="@dark", op="sub"),
       S("ell", id="blowLip", bone="head", c=[BX + 0.012, back(BX) - 0.002, 0], r=[0.012, 0.009, 0.022], k=0.008, color="@skin")]

# THE DORSAL RIDGE: no fin -- a LOW LONG keel on the back's hinder half, 6 cm at its highest, sloping both ways
FB0, FB1, FH = 0.08, -0.7, 0.035
base_y = back((FB0 + FB1) / 2) - 0.03
f_le = lambda t: FB0 - 0.45 * t
f_te = lambda t: FB1 + 0.25 * t
f_y = lambda t: base_y + t * (FH + 0.03)
sh.append(dorsal_sheet("ridge", "body", back, f_le, f_te, f_y, (-0.4, f_y(1.0) - 0.006), 0.034, "@back", n=40, rows=7, le_max=0.95,
                       fair={"r": 0.035}))

# THE FLIPPERS: big broad PADDLES (0.42 m), the chord wide all along and the tip squared-round, set low behind the neck
sd = norm([-0.45, -0.6, 0.66]); cdir = [1.0, -0.1, 0.2]
chord = lambda t: 0.17 * (1 - 0.15 * t) * (1 if t < 0.75 else math.sqrt(max(0.0, 1 - ((t - 0.75) / 0.25) ** 2)) * 0.8 + 0.2)
root = [PECT[0] + 0.03, PECT[1], PECT[2] - 0.02]
sh.append(flipper_sheet("pect", "pectL", root, sd, cdir, 0.42, chord, 0.024, "@skin", le_off=lambda t: 0.02 * math.sin(math.pi * t),
                        sweep=lambda t: 0.06 * t * t, sink=0.025, fair={"r": 0.022}, n=80, m=32))

# THE FLUKES: broad (0.62 m across), the tips rounded, the trailing edge a little concave each side of the notch
YF = 0.012
SP = 0.31
fl_le = lambda z: -0.96 - 0.16 * (z / SP) ** 1.6 + 0.04 * math.exp(-z / 0.03)
fl_te = lambda z: -1.22 + 0.03 * math.exp(-z / 0.02) + 0.03 * math.sin(math.pi * min(1.0, z / SP)) - 0.03 * (z / SP) ** 2.5
sh.append(fluke_sheet2("flukes", "fluke", fl_le, fl_te, lambda z: YF - 0.008 * (z / SP) ** 2, SP, (fl_te(SP) - 0.01, SP + 0.01), -0.95, 0.02,
                       0.03, "@skin", n=64, rows=8, nz=16, fair={"r": 0.03}, swell=[0.04, 0.1]))

# THE MARKINGS: pink, greyer along the back (the shade); blotches of brighter pink (scar tissue) on the flanks; a pale chin
sh += [paint("chinP", [1.0, -0.095, 0], [0.22, 0.02, 0.03], "@pale", k=0.01, mirror=False),
       paint("flankP0", [0.2, -0.02, 0.17], [0.12, 0.06, 0.04], "@scar", k=0.03),
       paint("flankP1", [-0.15, 0.04, 0.17], [0.09, 0.05, 0.04], "@scar", k=0.03),
       paint("flankP2", [-0.45, -0.03, 0.12], [0.08, 0.04, 0.04], "@scar", k=0.03),
       paint("eyeRing", [0.79, -0.05, 0.09], [0.018, 0.013, 0.03], "@back", k=0.006, kc=0.008)]
wet(sh, 0.14)

E = [0.79, -0.048, surf_z(0.79, -0.048) - 0.004]
d = {
    "name": "river-dolphin",
    "_about": ("THE AMAZON RIVER DOLPHIN, the BOTO (Inia geoffrensis; 2026-12-21, code/tools/creaturegen/rework/living3/river_dolphin.py, on "
               "the porpoise's plan over bigD_lib/cetlib): a grown male 2.3 m -- a LONG THIN BEAK with its teeth showing along the gum, a "
               "BULGING round MELON set off steeply above it, small eyes over the mouth's corner, a FLEXIBLE NECK (a waist behind the "
               "head, the head turning side to side), NO true dorsal fin but a LOW LONG RIDGE along the back's hinder half, big broad "
               "PADDLE flippers, broad flukes. PINK, greyer along the back, brighter pink blotches on the flanks; the young grey. "
               "Rivers of the Amazon and Orinoco. A swimmer (`fly`): its tail pitches on four bones a beat apart. Written whole by its script."),
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.3, 1.2], "speed": [0.8, 2.0], "hz": HZ}},
    "colors": {"skin": "#d99a9a", "back": "#9c8486", "pale": "#f0c8c4", "scar": "#ec9aa0", "dark": "#5a4446", "tooth": "#ece4d8"},
    "coats": [{"name": "pink male"}, {"name": "pink male"},
              {"name": "pink-grey", "skin": "#bc9898", "back": "#8a7c80", "scar": "#d49aa0"},
              {"name": "grey young", "scale": 0.55, "skin": "#9aa0a6", "back": "#6e7478", "pale": "#c4c8cc", "scar": "#a8aab0"}],
    "parts": R.parts,
    "sculpt": {
        "keep": [],
        "mottle": {"amount": 0},
        "shade": {"back": "#9a8487", "belly": "#f0bcb8", "k": 0.08, "at": 0.02, "mode": "mix", "on": "@skin", "tol": 0.2},
        "mesh": {"cell": 0.0096, "tris": [10000, 3000], "focus": {"head": 3}, "far": 14},
        "shape": sh,
        "eyes": {"at": E, "from": [0.79, -0.048, 0], "r": 0.009, "color": "#140c0c", "iris": "#2a1a14", "pupil": "round", "lid": False,
                 "sink": 0.45, "socket": 1.05, "bone": "head"},
    },
}
PATH = "sea/river-dolphin"
save(PATH, d)
index("creatures/" + PATH, "creatures/sea/")
check("creatures/" + PATH)
if "--shot" in sys.argv:
    face("creatures/" + PATH, "river-dolphin", 0.85, 0.0, 0.9, views="side,q,top")
