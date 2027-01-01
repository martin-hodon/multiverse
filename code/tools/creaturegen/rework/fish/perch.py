# EUROPEAN PERCH (Perca fluviatilis), 30 cm. What makes it a perch: a humped back rising behind a small head, TWO
# separate dorsal fins -- the first tall and SPINY (its membrane notched between the spines, a black blotch at its
# rear), the second soft -- 5-8 dark VERTICAL BARS down greenish-gold flanks, the pelvic and anal fins and the lower
# tail bright red-orange, a big terminal mouth, a spiny gill cover, a big golden eye.
from flib import *

L = 0.30
XM, XS, XT = -0.05, -0.2, -0.31
bone = bone_by_x(XM, XS, XT)
st = [(0.5, 0.004, -0.018, 0.008), (0.47, 0.022, -0.036, 0.022), (0.42, 0.05, -0.058, 0.036), (0.35, 0.09, -0.08, 0.05),
      (0.27, 0.125, -0.094, 0.058), (0.18, 0.14, -0.1, 0.062), (0.08, 0.134, -0.097, 0.059), (-0.02, 0.112, -0.084, 0.051),
      (-0.12, 0.08, -0.062, 0.039), (-0.22, 0.05, -0.04, 0.025), (-0.3, 0.04, -0.032, 0.018), (-0.33, 0.038, -0.03, 0.016)]
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.27}      # (small ctenoid scales: ~60 along the lateral line)
sh = loft(st, 11, bone, "@body", ids="trunk", pat="rowscales", frame=FR, pat_x=0.33)
sh += [
    S("ell", id="cheek", c=[0.36, -0.012, 0], r=[0.085, 0.07, 0.05], k=0.012, color="@body"),
    S("ell", id="snout", c=[0.45, 0.018, 0], r=[0.05, 0.028, 0.026], k=0.01, color="@back"),
    S("ell", id="jaw", c=[0.455, -0.03, 0], r=[0.05, 0.014, 0.026], k=0.008, kc=0.004, color="@pale"),
    gape(st, [(0.51, -0.012), (0.49, -0.014), (0.455, -0.019), (0.42, -0.024)], 0.0065),
    S("tube", id="opspine", pts=[[0.31, 0.012, 0.056, 0.004], [0.285, 0.008, 0.052, 0.003], [0.268, 0.006, 0.047, 0.0015]], k=0.003, color="@gill", mirror=True),   # (the gill cover's spine)
    S("tube", id="line", pts=[[0.3, 0.07, 0.056, 0.0018], [0.15, 0.09, 0.062, 0.0018], [0.0, 0.075, 0.054, 0.0016], [-0.15, 0.04, 0.034, 0.0015], [-0.3, 0.01, 0.018, 0.0013]], k=0.001, kc=0.001, color="@line", op="paint", mirror=True),
]
# the dark bars, Y-ish: broad on the back, fading down the flank above the belly
sh += bars([0.215, 0.13, 0.045, -0.04, -0.125, -0.205, -0.27], 0.075, 0.1, 0.016, taper=[1, 1.05, 1.05, 1, .9, .75, .55], kc=0.008)
# fins: the SPINY first dorsal (its top notched between spines), the soft second, the anal, the pelvics under the
# pectorals, the pale pectorals, a slightly forked tail
d1 = [[0.27, 0.12, 0], [0.255, 0.215, 0], [0.235, 0.205, 0], [0.215, 0.245, 0], [0.19, 0.228, 0], [0.165, 0.248, 0], [0.14, 0.226, 0],
      [0.115, 0.236, 0], [0.09, 0.21, 0], [0.065, 0.2, 0], [0.04, 0.165, 0], [0.02, 0.15, 0], [0.005, 0.128, 0], [0.1, 0.128, 0], [0.2, 0.13, 0]]
sh += F(d1, "@fin", "dorsal", bone=bone, smooth=0)
sh += [S("ell", id="blotch", c=[0.06, 0.17, 0], r=[0.032, 0.026, 0.0016], k=0.001, color="@dark")]   # (the black blotch at the spiny fin's rear)
sh += F([[-0.005, 0.11, 0], [-0.02, 0.2, 0], [-0.06, 0.2, 0], [-0.12, 0.165, 0], [-0.165, 0.12, 0], [-0.18, 0.06, 0], [-0.1, 0.08, 0]], "@fin", "dorsal2", bone=bone)
sh += F([[-0.08, -0.07, 0], [-0.1, -0.16, 0], [-0.14, -0.155, 0], [-0.19, -0.1, 0], [-0.2, -0.04, 0], [-0.14, -0.055, 0]], "@fin2", "anal", bone=bone)
sh += F([[0.28, -0.09, 0.02], [0.24, -0.095, 0.024], [0.17, -0.165, 0.045], [0.2, -0.175, 0.04], [0.25, -0.13, 0.03]], "@fin2", "pelvic", mirror=True)
sh += F([[0.3, -0.025, 0.05], [0.29, -0.05, 0.052], [0.2, -0.075, 0.095], [0.18, -0.045, 0.1], [0.21, -0.01, 0.09], [0.28, 0.0, 0.055]], "@pect", "pectoral", mirror=True)
sh += F([[-0.305, 0.03, 0], [-0.38, 0.09, 0], [-0.47, 0.135, 0], [-0.5, 0.115, 0], [-0.455, 0.0, 0], [-0.5, -0.115, 0], [-0.47, -0.135, 0],
         [-0.38, -0.09, 0], [-0.305, -0.026, 0]], "@tail", "caudal", bone="tail")
eyes = {"at": [0.405, 0.035, 0.034], "from": [0.39, 0.03, 0], "r": 0.021, "color": "#0a0a04", "iris": "#d8b030", "pupil": "round", "lid": "@body", "sink": 0.35, "bone": "body"}

R = swimmer_rig(L, XM, XS, XT, 2.2, 0.1)
d = {
    "name": "perch",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/perch.py): a European perch, 30 cm -- a HUMPED back rising behind a small head, "
              "deepest over the pelvics; a big terminal mouth, the gill cover's edge carved and its spine; TWO separate dorsal fins, the first tall and SPINY "
              "(the membrane notched between the spines, a black blotch at its rear), the second soft; 7 dark VERTICAL BARS, broad on the back and fading down the "
              "greenish-gold flanks to a pale belly; the pelvic and anal fins red-orange, the tail orange-brown, the pectorals pale amber; small rowed scales, the "
              "lateral line painted; a big golden eye. Each fin is one membrane sheet. A SWIMMER (the fish's plumbing: `fly`, `alt` its depth).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.3, 1.2], "speed": [0.3, 0.9], "hz": 2.2}},
    "colors": {"body": "#a4a448", "back": "#46562a", "pale": "#ece4bc", "bar": "#26301a", "fin": "#7a7c5c", "fin2": "#e0582a", "pect": "#d0a050",
               "tail": "#b8702e", "gill": "#3a4220", "line": "#5a6a34", "dark": "#100e08"},
    "coats": [{"name": "European perch"}, {"name": "perch (dark, weedy lake)", "body": "#7a8a3e", "back": "#2e3c1c", "bar": "#161c0e"},
              {"name": "perch (pale, clear water)", "body": "#c0b85e", "back": "#6a7638", "bar": "#3a4424", "fin2": "#e86a34"},
              {"name": "yellow perch", "body": "#d0b840", "back": "#6a6a2a", "bar": "#3e3a1a", "fin2": "#d88030", "tail": "#a08a40"}],
    "parts": R.parts,
}
write("perch", L, d, sh, eyes, cell=0.005, shade={"back": "@back", "belly": "@pale", "k": 0.04, "at": -0.02, "mode": "mix", "tol": 0.3})
