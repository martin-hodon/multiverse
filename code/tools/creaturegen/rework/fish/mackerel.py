# ATLANTIC MACKEREL (Scomber scombrus), 35 cm. What makes it a mackerel: a SPINDLE, round in section and pointed at both
# ends, the pointed snout, a big eye with a clear fatty lid; two dorsal fins widely apart (the first spiny, folding into
# a groove), then a row of five little FINLETS above and below before a slender stalk with two small keels and a
# deeply FORKED stiff tail; the back iridescent blue-green with ~25 black WAVY BARS, the flanks and belly silver-white.
from flib import *

L = 0.35
XM, XS, XT = -0.06, -0.22, -0.33
bone = bone_by_x(XM, XS, XT)
st = [(0.5, 0.002, -0.01, 0.006), (0.47, 0.016, -0.024, 0.017), (0.42, 0.036, -0.042, 0.032), (0.34, 0.06, -0.06, 0.048),
      (0.24, 0.076, -0.072, 0.058), (0.12, 0.08, -0.076, 0.061), (0.0, 0.072, -0.068, 0.056), (-0.12, 0.052, -0.05, 0.042),
      (-0.22, 0.03, -0.03, 0.025), (-0.3, 0.016, -0.016, 0.013), (-0.34, 0.014, -0.014, 0.012)]
sh = loft(st, 11, bone, "@body", ids="trunk")
sh += [
    S("ell", id="cheek", c=[0.36, -0.01, 0], r=[0.08, 0.05, 0.044], k=0.01, color="@body"),
    S("ell", id="snout", c=[0.44, 0.012, 0], r=[0.06, 0.022, 0.024], k=0.008, color="@back"),
    S("ell", id="jaw", c=[0.45, -0.022, 0], r=[0.055, 0.011, 0.022], k=0.006, kc=0.003, color="@pale"),
    gape(st, [(0.505, -0.008), (0.485, -0.011), (0.45, -0.016), (0.415, -0.021)], 0.0045, inset=1.02),
    S("tube", id="gill", pts=[[0.32, 0.055, 0.04, 0.0035], [0.29, 0.02, 0.054, 0.004], [0.283, -0.02, 0.056, 0.004], [0.293, -0.05, 0.046, 0.0035], [0.315, -0.066, 0.03, 0.003]], k=0.003, color="@gill", op="sub", mirror=True),
    # the two small keels either side of the tail's stalk
    S("ell", id="keel", bone="stock", c=[-0.3, 0.0, 0.012], r=[0.03, 0.004, 0.004], k=0.003, color="@body", mirror=True),
]
# the WAVY BARS: dark strokes over the back, each a zig-zag from the mid-flank up over the top to the other side
for i in range(11):
    x = 0.26 - i * 0.045
    top, bot, hw = smooth_profile(st, x)
    if top < 0.02: break
    mid = (top + bot) / 2
    w = 0.012
    pts = [[x + w, mid + 0.006, hw * 0.98, 0.008], [x - w, mid + (top - mid) * 0.55, hw * 0.85, 0.009], [x + w * 0.6, top * 0.97, hw * 0.35, 0.009], [x, top + 0.002, 0, 0.009]]
    sh.append(S("tube", id=f"wave{i}", pts=pts, k=0.002, kc=0.007, color="@bar", op="paint", mirror=True))
# fins: the spiny first dorsal, the small second, the anal under it, five finlets above and below (one sawtooth sheet
# each), pelvics, short high pectorals, the deeply forked tail
sh += F([[0.2, 0.074, 0], [0.18, 0.15, 0], [0.15, 0.145, 0], [0.11, 0.12, 0], [0.06, 0.09, 0], [0.03, 0.076, 0], [0.12, 0.08, 0]], "@fin", "dorsal", bone=bone, smooth=0)
sh += F([[-0.06, 0.06, 0], [-0.075, 0.11, 0], [-0.1, 0.1, 0], [-0.125, 0.05, 0], [-0.09, 0.055, 0]], "@fin", "dorsal2", bone=bone)
sh += F([[-0.08, -0.056, 0], [-0.095, -0.1, 0], [-0.12, -0.092, 0], [-0.14, -0.044, 0], [-0.11, -0.05, 0]], "@fin2", "anal", bone=bone)
def finlets(sign, x0, n=5, dx=0.034):
    pts = []
    for j in range(n):
        x = x0 - j * dx
        y = smooth_profile(st, x)[0 if sign > 0 else 1]
        pts += [[x + 0.004, y - sign * 0.002, 0], [x - 0.008, y + sign * 0.022, 0], [x - 0.016, y + sign * 0.004, 0]]
    x = x0 - n * dx + 0.012
    return pts + [[x, smooth_profile(st, x)[0 if sign > 0 else 1] - sign * 0.006, 0], [x0, smooth_profile(st, x0)[0 if sign > 0 else 1] - sign * 0.006, 0]]
sh += F(finlets(1, -0.14), "@fin", "finletsU", bone=bone, smooth=0, rays=False)
sh += F(finlets(-1, -0.15), "@fin", "finletsL", bone=bone, smooth=0, rays=False)
sh += F([[0.24, -0.066, 0.02], [0.215, -0.07, 0.024], [0.17, -0.11, 0.036], [0.19, -0.114, 0.032], [0.22, -0.09, 0.028]], "@fin2", "pelvic", mirror=True)
sh += F([[0.29, 0.0, 0.05], [0.285, -0.022, 0.054], [0.2, -0.02, 0.08], [0.19, -0.005, 0.082], [0.22, 0.01, 0.07], [0.275, 0.014, 0.052]], "@fin", "pectoral", mirror=True)
sh += F([[-0.325, 0.012, 0], [-0.39, 0.07, 0], [-0.47, 0.14, 0], [-0.5, 0.138, 0], [-0.455, 0.06, 0], [-0.42, 0.0, 0], [-0.455, -0.06, 0],
         [-0.5, -0.138, 0], [-0.47, -0.14, 0], [-0.39, -0.07, 0], [-0.325, -0.012, 0]], "@tail", "caudal", bone="tail", smooth=0)
eyes = {"at": [0.4, 0.024, 0.033], "from": [0.385, 0.02, 0], "r": 0.02, "color": "#0a0c0c", "iris": "#8a9494", "pupil": "round", "lid": "@body", "sink": 0.35, "bone": "body"}

R = swimmer_rig(L, XM, XS, XT, 3.0, 0.07, degs=(2, 7, 16))
d = {
    "name": "mackerel",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/mackerel.py): an Atlantic mackerel, 35 cm -- a SPINDLE, round in section and pointed at "
              "both ends, the pointed snout, a big eye; two dorsal fins widely apart (the first spiny), the anal under the second, then FIVE FINLETS above and "
              "below (each row one sawtooth sheet) before a slender stalk with two small keels and a deeply FORKED stiff tail; the back iridescent "
              "blue-green with ~11 black WAVY BARS zig-zagging over it (painted strokes), the flanks and belly bright silver-white. A fast schooling "
              "SWIMMER (the fish's plumbing).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.4, 1.6], "speed": [0.6, 1.8], "hz": 3.0}},
    "colors": {"body": "#cad4d8", "back": "#2a6a70", "pale": "#f0f2f0", "bar": "#0e1a1e", "fin": "#5a7478", "fin2": "#c8d0d0", "tail": "#3a5458",
               "gill": "#30484c", "dark": "#0a0e10"},
    "coats": [{"name": "Atlantic mackerel"}, {"name": "mackerel (bluer)", "back": "#2a5a80", "fin": "#4a6a84", "tail": "#2e4a64"},
              {"name": "chub mackerel", "back": "#3a6a5a", "bar": "#203430", "body": "#d0d4c8"}],
    "parts": R.parts,
}
write("mackerel", L, d, sh, eyes, cell=0.0036, tris=(5000, 1500), shade={"back": "@back", "belly": "@pale", "k": 0.03, "at": 0.005, "mode": "mix", "tol": 0.25})
