# THE HARBOUR PORPOISE (Phocoena phocoena), 1.6 m (2026-11-21, rework/bigmam): what makes it a porpoise and not a small
# dolphin -- STOCKY and rounded (deepest just ahead of the middle), a small round head with NO BEAK: the forehead
# sloping evenly down to a blunt short snout, the mouth small and short; a low TRIANGULAR dorsal fin just behind the
# middle (straight leading edge, the trailing edge nearly upright -- not falcate); small rounded dark flippers set well
# forward; dark grey back, paler grey flanks, a white belly, a dark line from the mouth's corner back to the flipper.
# Built from scratch on the dolphin's plan (sc/sea3/gen/dolphin.py) with its own stations, head, fins and colours.
from bigD_lib import *

HZ = 1.3
XH, XN = 0.7, -0.9                    # the snout's tip, the fluke notch
XT = [-0.14, -0.4, -0.6, -0.71]
PECT = [0.43, -0.105, 0.105]
R, bone_x = cet_rig(0.42, PECT, XT, HZ, 0.16, 0.12)

# THE BODY (x, top, bottom, half width): no beak -- the profile one smooth blunt cone from the snout to the forehead
ST = [(0.725, -0.042, -0.074, 0.016), (0.705, -0.016, -0.09, 0.034), (0.675, 0.01, -0.104, 0.05), (0.635, 0.038, -0.118, 0.066),
      (0.575, 0.07, -0.134, 0.086), (0.505, 0.098, -0.149, 0.106), (0.425, 0.125, -0.161, 0.125), (0.325, 0.15, -0.172, 0.145),
      (0.2, 0.17, -0.178, 0.16), (0.06, 0.178, -0.176, 0.165), (-0.08, 0.172, -0.163, 0.157), (-0.2, 0.155, -0.14, 0.137), (-0.32, 0.13, -0.11, 0.105),
      (-0.44, 0.102, -0.077, 0.072), (-0.56, 0.074, -0.048, 0.044), (-0.66, 0.052, -0.027, 0.028), (-0.72, 0.038, -0.013, 0.022),
      (-0.76, 0.028, -0.004, 0.016), (-0.8, 0.02, 0.004, 0.008)]
sh, back, belly, surf_z = trunk(ST, 0.42, XT, "@skin", k=0.03, step=0.04, ov=0.04)
sh += keels(bone_x, back, belly, [-0.44, -0.56, -0.65], [-0.5, -0.6, -0.67], 0.012, 0.016, "@skin", XT[3] + 0.02)

# THE HEAD: a slight rounded swelling of the forehead (no melon set off by a crease), the lower jaw a shade short of
# the upper; the small MOUTH a short line rising a little to its corner
sh += [S("ell", id="brow", bone="head", c=[0.6, 0.015, 0], r=[0.09, 0.06, 0.06], k=0.04, color="@skin"),
       S("ell", id="chin", bone="head", c=[0.64, -0.07, 0], r=[0.07, 0.03, 0.045], k=0.03, color="@skin")]
LIP = [(0.722, -0.056), (0.705, -0.062), (0.68, -0.064), (0.655, -0.061), (0.638, -0.054)]
sh += [S("tube", id="mouth", bone="head", pts=[[x, y, surf_z(x, y) if i else 0.0, 0.003] for i, (x, y) in enumerate(LIP)],
         k=0.003, kc=0.002, color="@dark", op="paint", mirror=True)]
BX = 0.47
sh += [S("ell", id="blow", bone="head", c=[BX, back(BX) + 0.002, 0], r=[0.006, 0.01, 0.02], k=0.004, color="@dark", op="sub"),
       S("ell", id="blowLip", bone="head", c=[BX + 0.01, back(BX) - 0.002, 0], r=[0.01, 0.008, 0.019], k=0.007, color="@skin")]

# THE DORSAL FIN: low and TRIANGULAR (0.14 m), its leading edge straight and sloping back, the tip a rounded point,
# the trailing edge nearly upright and a touch concave; its front edge with a row of small tubercles (too small: left)
FB0, FB1, FH = 0.1, -0.13, 0.14
base_y = back((FB0 + FB1) / 2) - 0.02
f_le = lambda t: FB0 - 0.19 * t + 0.05 * (1 - t / 0.15) ** 2 * (t < 0.15)
f_te = lambda t: FB1 - 0.03 * t + 0.015 * math.sin(math.pi * t) - 0.05 * (1 - t / 0.15) ** 2 * (t < 0.15)
f_y = lambda t: base_y + t * (FH + 0.02)
sh.append(dorsal_sheet("fin", "body", back, f_le, f_te, f_y, (FB1 - 0.03, f_y(1.0) - 0.002), 0.022, "@dark", n=40, rows=7, le_max=0.9,
                       fair={"r": 0.025}))

# THE FLIPPERS: small (0.2 m), oval with rounded tips, set low and well forward, swept back and down; dark
sd = norm([-0.55, -0.55, 0.62]); cdir = [1.0, -0.1, 0.2]
chord = lambda t: 0.085 * (1 - 0.35 * t) * (1 if t < 0.7 else math.sqrt(max(0.0, 1 - ((t - 0.7) / 0.3) ** 2)) * 0.85 + 0.15)
root = [PECT[0] + 0.02, PECT[1], PECT[2] - 0.015]
sh.append(flipper_sheet("pect", "pectL", root, sd, cdir, 0.2, chord, 0.016, "@dark", le_off=lambda t: 0.012 * math.sin(math.pi * t),
                        sweep=lambda t: 0.04 * t * t, sink=0.015, fair={"r": 0.014}, n=80, m=32))

# THE FLUKES: 0.45 m across, the tips rounded-pointed, the trailing edge gently concave each side of a notch; dark
YF = 0.008
SP = 0.225
fl_le = lambda z: -0.69 - 0.13 * (z / SP) ** 1.7 + 0.03 * math.exp(-z / 0.02)
fl_te = lambda z: -0.9 + 0.02 * math.exp(-z / 0.015) + 0.022 * math.sin(math.pi * min(1.0, z / SP)) - 0.03 * (z / SP) ** 2.5
sh.append(fluke_sheet2("flukes", "fluke", fl_le, fl_te, lambda z: YF - 0.006 * (z / SP) ** 2, SP, (fl_te(SP) - 0.008, SP + 0.008), -0.68, 0.014,
                       0.026, "@dark", n=64, rows=8, nz=16, fair={"r": 0.022}, swell=[0.03, 0.08]))

# THE MARKINGS: the dark back fading down the flanks (the shade), the white belly reaching up the flank behind the
# flipper; a dark stripe from the mouth's corner to the flipper; the chin dark-lipped
sh += [paint("lipLine", [0.56, -0.085, 0.085], [0.1, 0.01, 0.05], "@dark", k=0.008, kc=0.01, rot=[0, 0, 22]),
       paint("bellyW", [0.08, -0.16, 0], [0.42, 0.045, 0.15], "@pale", k=0.03, mirror=False),
       paint("eyeDk", [0.6, -0.025, 0.083], [0.02, 0.014, 0.04], "@dark", k=0.008, kc=0.008)]
wet(sh, 0.16)

d = {
    "name": "porpoise",
    "_about": "THE HARBOUR PORPOISE (2026-11-21, code/tools/creaturegen/rework/bigmam/porpoise.py, built from scratch on the dolphin's plan): 1.6 m, STOCKY and rounded, a small round head with NO BEAK (the forehead sloping evenly to a blunt snout, a small short mouth), a low TRIANGULAR dorsal fin just behind the middle (straight leading edge, the trailing edge nearly upright), small rounded dark flippers set well forward, 0.45 m flukes; dark grey back fading to paler flanks and a white belly, a dark line from the mouth's corner to the flipper. A swimmer (`fly`): its tail pitches on four bones a beat apart. Written whole by its script.",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.5, 1.6], "speed": [1.2, 2.6], "hz": HZ}},
    "colors": {"skin": "#4e555c", "pale": "#dcdcd8", "dark": "#2c3136", "grey": "#8a9096"},
    "coats": [{"name": "harbour porpoise"}, {"name": "dark porpoise", "skin": "#3a4046", "grey": "#6c7278"}],
    "parts": R.parts,
    "sculpt": {
        "keep": [],
        "mottle": {"amount": 0},
        "shade": {"back": "#40474e", "belly": "#d8d8d4", "k": 0.07, "at": -0.09, "mode": "mix", "on": "@skin", "tol": 0.2},
        "mesh": {"cell": 0.0078, "tris": [9000, 2800], "focus": {"head": 3}, "far": 12},
        "shape": sh,
        "eyes": {"at": [0.6, -0.025, 0.083], "from": [0.6, -0.025, 0], "r": 0.009, "color": "#060606", "iris": "#2a1c12", "pupil": "round", "lid": False, "sink": 0.4, "socket": 1.05, "bone": "head"},
    },
}
save("sea/porpoise", d)
if "--shot" in sys.argv: shot("creatures/sea/porpoise", "porpoise")
