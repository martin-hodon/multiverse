# THE BELUGA (Delphinapterus leucas), an adult, 4.0 m (2026-11-21, rework/bigmam): what makes it a beluga -- WHITE;
# a big round BULBOUS MELON over a short stubby beak (the mouth a short line turned up at the corner); a real NECK (its
# neck vertebrae are free: a narrowing behind the head and a fold, the head turning on it -- the rig's own `neck`
# bone); NO dorsal fin, a low rough DORSAL RIDGE along the back's rear half instead; a stout body; short broad
# PADDLE flippers; broad flukes, the trailing edge convex and wavy. Built from scratch on the
# dolphin's plan (sc/sea3/gen/dolphin.py: trunk tubes, faired fin sheets) -- the narwhal is its cousin, but the beluga
# needs the melon, the neck and plain white skin, so nothing of the narwhal's coat or meshes is borrowed.
from bigD_lib import *

L, XS = 4.0, 1.6
X = lambda s: XS - s * L
HZ = 0.8
XT = [X(0.55), X(0.71), X(0.85), X(0.93)]
XH, XNK = X(0.12), X(0.2)               # the head's joint (on the neck), the neck's joint (on the body)
PECT = [X(0.215), -0.32, 0.34]
R, bone_x = cet_rig(XH, PECT, XT, HZ, 0.45, 0.28, neck=XNK, head_deg=9.0, pect_deg=6.0, degs=(3.0, 6.5, 9.5, 15.0))

# THE BODY (s, top, bottom, half width): the head small for the body, a NECK narrowing behind it, the trunk stout and
# deepest ~0.42 back, the stock narrowing hard and keeled
TS = [(0.0, -0.13, -0.24, 0.06), (0.018, -0.03, -0.29, 0.15), (0.045, 0.08, -0.33, 0.22), (0.08, 0.17, -0.35, 0.27),
      (0.12, 0.22, -0.36, 0.29), (0.16, 0.245, -0.37, 0.295), (0.2, 0.27, -0.39, 0.32), (0.25, 0.36, -0.45, 0.4),
      (0.31, 0.44, -0.5, 0.47), (0.38, 0.49, -0.53, 0.505), (0.45, 0.49, -0.52, 0.5), (0.52, 0.45, -0.47, 0.46),
      (0.6, 0.38, -0.39, 0.38), (0.68, 0.29, -0.29, 0.28), (0.76, 0.2, -0.19, 0.18), (0.83, 0.13, -0.11, 0.11),
      (0.88, 0.09, -0.065, 0.07), (0.91, 0.065, -0.04, 0.05), (0.935, 0.04, -0.016, 0.032)]
ST = [(X(s), t, b, w) for s, t, b, w in TS]
sh, back, belly, surf_z = trunk(ST, XH, XT, "@skin", k=0.08, step=0.1, ov=0.08, neck=XNK)
sh += keels(bone_x, back, belly, [X(0.76), X(0.82), X(0.88)], [X(0.78), X(0.84), X(0.89)], 0.04, 0.05, "@skin", XT[3] + 0.03)

# THE HEAD: the MELON a big round bulge, its front well ahead of and above the short BEAK; the beak's lips thick, the
# lower jaw as long as the upper; the cheeks full, the throat deep
sh += [S("ell", id="melon", bone="head", c=[X(0.08), 0.07, 0], r=[0.27, 0.23, 0.25], k=0.1, color="@skin"),
       S("ell", id="melonTop", bone="head", c=[X(0.1), 0.11, 0], r=[0.22, 0.15, 0.21], k=0.1, color="@skin"),
       S("ell", id="beak", bone="head", c=[X(0.01), -0.2, 0], r=[0.16, 0.068, 0.115], k=0.05, color="@skin"),
       S("ell", id="jaw", bone="head", c=[X(0.02), -0.262, 0], r=[0.17, 0.055, 0.115], k=0.05, color="@skin"),
       S("ell", id="cheek", bone="head", c=[X(0.1), -0.18, 0.0], r=[0.22, 0.17, 0.3], k=0.1, color="@skin"),
       S("ell", id="throat", bone="neck", c=[X(0.17), -0.32, 0], r=[0.3, 0.1, 0.24], k=0.1, color="@skin")]
# the MOUTH: short, from the beak's front back along the lips' join, turned up at its corner (the beluga's "smile")
LIP = [(X(0.0) - 0.09, -0.228), (X(0.0) - 0.04, -0.236), (X(0.008), -0.24), (X(0.03), -0.238), (X(0.052), -0.226), (X(0.068), -0.2)]
def ell_z(c, r, x, y):
    q = 1 - ((x - c[0]) / r[0]) ** 2 - ((y - c[1]) / r[1]) ** 2
    return r[2] * math.sqrt(q) if q > 0 else 0.0
def head_z(x, y):   # (the skin's half width at x, y: the trunk tube, the beak, the jaw -- the widest)
    return max(surf_z(x, y), ell_z([X(0.01), -0.2], [0.16, 0.068, 0.115], x, y), ell_z([X(0.02), -0.262], [0.17, 0.055, 0.115], x, y))
sh += [S("tube", id="mouth", bone="head", pts=[[x, y, head_z(x, y) - 0.004 if i else 0.0, 0.016] for i, (x, y) in enumerate(LIP)],
         k=0.008, kc=0.008, color="@lip", op="paint", mirror=True)]
# the NECK's fold: a soft crease across the throat and sides where the head turns on the neck
sh += [S("ell", id="neckFold", bone="neck", c=[X(0.175), -0.12, 0], r=[0.035, 0.3, 0.33], k=0.04, color="@fold", op="paint", kc=0.06)]
BX = X(0.15)
sh += [S("ell", id="blow", bone="head", c=[BX, back(BX) + 0.006, 0], r=[0.02, 0.025, 0.06], k=0.012, color="@lip", op="sub"),
       S("ell", id="blowLip", bone="head", c=[BX + 0.03, back(BX) - 0.006, 0], r=[0.035, 0.025, 0.06], k=0.025, color="@skin")]

# THE DORSAL RIDGE: no fin -- a low rough crest along the rear half of the back, of irregular bumps on a low ridge
rpts = []
for i in range(9):
    t = i / 8; x = lerpf(X(0.44), X(0.74), t)
    rpts.append([x, back(x) - 0.035 + 0.018 * math.sin(math.pi * t), 0, 0.04 + 0.008 * math.sin(math.pi * t)])
sh.append(S("tube", id="ridge", bone="tail1", pts=rpts, k=0.05, color="@skin"))
for i, (s, up, rx) in enumerate([(0.48, 0.012, 0.05), (0.52, 0.022, 0.06), (0.56, 0.016, 0.045), (0.6, 0.026, 0.06), (0.64, 0.018, 0.05), (0.68, 0.016, 0.045), (0.71, 0.01, 0.04)]):
    x = X(s)
    sh.append(S("ell", id=f"bump{i}", bone=bone_x(x), c=[x, back(x) + up - 0.014, 0.004 * (1 if i % 2 else -1)], r=[rx, 0.032, 0.03], k=0.03, color="@skin"))

# THE FLIPPERS: short broad PADDLES (0.5 m), rounded, set low behind the neck, (the up-curled tips of an old adult left out: a curl in the sheet tore its root)
sd = norm([-0.38, -0.55, 0.74]); cdir = [1.0, -0.15, 0.1]
chord = lambda t: 0.27 * (1 - 0.25 * t) * (1 if t < 0.62 else math.sqrt(max(0.0, 1 - ((t - 0.62) / 0.38) ** 2)) * 0.9 + 0.1)
root = [PECT[0] + 0.05, PECT[1] + 0.02, surf_z(PECT[0] + 0.05, PECT[1] + 0.02) - 0.1]
sh.append(flipper_sheet("pect", "pectL", root, sd, cdir, 0.5, chord, 0.06, "@skin", le_off=lambda t: 0.03 * math.sin(math.pi * t),
                        sweep=lambda t: 0.06 * t * t, sink=0.12, fair={"r": 0.05}, n=120, m=48))

# THE FLUKES: 1.0 m across, broad, the trailing edge CONVEX (bulging back) each side of the notch, a little wavy
SP = 0.5
fl_le = lambda z: X(0.925) - 0.25 * (z / SP) ** 1.6 + 0.08 * math.exp(-z / 0.04)
fl_te = lambda z: X(1.0) + 0.05 * math.exp(-z / 0.03) - 0.06 * math.sin(math.pi * min(1.0, z / SP) * 0.9) + 0.012 * math.sin(z / SP * 9) + 0.11 * (z / SP) ** 3
sh.append(fluke_sheet2("flukes", "fluke", fl_le, fl_te, lambda z: 0.02 - 0.03 * (z / SP) ** 2, SP, (fl_te(SP) + 0.02, SP + 0.01), X(0.925) + 0.02, 0.04,
                       0.07, "@skin", n=72, rows=8, nz=18, fair={"r": 0.06}, swell=[0.08, 0.2]))

# THE COLOURING: white all over, a faint cream on the back (the summer's yellowing skin before the moult), the fin
# edges and the ridge a shade greyer, the mouth and blowhole a dull grey line
sh += [paint("ridgeTint", [X(0.6), back(X(0.6)), 0], [0.65, 0.07, 0.06], "@ridge", k=0.05, mirror=False, bone="tail1"),
       paint("flukeEdge", [X(0.99), 0.02, 0.3], [0.1, 0.05, 0.25], "@ridge", k=0.04, bone="fluke")]
wet(sh, 0.18)

d = {
    "name": "beluga",
    "_about": "THE BELUGA (2026-11-21, code/tools/creaturegen/rework/bigmam/beluga.py, built from scratch on the dolphin's plan): a white whale, 4 m -- the big round BULBOUS MELON over a short stubby beak (a short mouth turned up at the corner), a real NECK (a narrowing and a fold behind the head; the rig's own neck bone turns the head side to side), NO dorsal fin but a low rough DORSAL RIDGE along the rear half of the back, a stout body, short broad rounded PADDLE flippers, broad flukes with a convex wavy trailing edge. Coats: white (adult), creamy (the summer's yellowed skin), grey (a young one, smaller). A swimmer (`fly`); its tail pitches. Written whole by its script.",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.8, 3.0], "speed": [1.0, 2.2], "hz": HZ}},
    "colors": {"skin": "#e8e6e0", "lip": "#6a6866", "fold": "#d6d4ce", "ridge": "#d2d0ca"},
    "coats": [{"name": "white"}, {"name": "white"}, {"name": "creamy", "skin": "#e6dcc8", "fold": "#d4c8b2", "ridge": "#cfc4ae"},
              {"name": "grey young", "scale": 0.6, "skin": "#9aa0a6", "fold": "#8a9096", "ridge": "#828890", "lip": "#5a5e62"}],
    "parts": R.parts,
    "sculpt": {
        "keep": [],
        "mottle": {"amount": 0},
        "shade": {"back": "#e2e0da", "belly": "#f2f0ec", "k": 0.3, "at": -0.1, "mode": "mul", "on": "@skin", "tol": 0.2},
        "mesh": {"cell": 0.0216, "tris": [10000, 3000], "focus": {"head": 3}, "far": 16},
        "shape": sh,
        "eyes": {"at": [X(0.105), -0.14, 0.3], "from": [X(0.105), -0.14, 0], "r": 0.017, "color": "#060606", "iris": "#2a1c12", "pupil": "round", "lid": False, "sink": 0.4, "socket": 1.05, "bone": "head"},
    },
}
save("sea/beluga", d)
if "--shot" in sys.argv: shot("creatures/sea/beluga", "beluga")
