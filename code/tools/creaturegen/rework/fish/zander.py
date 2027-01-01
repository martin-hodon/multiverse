# ZANDER (pike-perch, Sander lucioperca), 65 cm. What makes it a zander, not a perch: LONG and slender (its depth a
# fifth of its length), a long pointed head with a wide gape reaching behind the eye and FANGS at the front of both
# jaws, a big GLASSY eye (milky silver: the tapetum), two dorsal fins close together -- the first spiny, both in rows of
# dark spots -- 8-12 diffuse dark SADDLE bars on a grey-green back over silver-white flanks, grey spotted fins.
from flib import *

L = 0.65
XM, XS, XT = -0.06, -0.21, -0.32
bone = bone_by_x(XM, XS, XT)
st = [(0.5, 0.003, -0.012, 0.007), (0.465, 0.018, -0.028, 0.019), (0.41, 0.038, -0.046, 0.031), (0.33, 0.064, -0.06, 0.043),
      (0.23, 0.084, -0.068, 0.049), (0.11, 0.092, -0.071, 0.051), (-0.01, 0.086, -0.066, 0.047), (-0.11, 0.07, -0.054, 0.037),
      (-0.21, 0.046, -0.036, 0.024), (-0.29, 0.034, -0.028, 0.017), (-0.33, 0.032, -0.027, 0.015)]
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.2}       # (small scales: ~85 along the lateral line)
sh = loft(st, 11, bone, "@body", ids="trunk", pat="rowscales", frame=FR, pat_x=0.3)
sh += [
    S("ell", id="cheek", c=[0.34, -0.01, 0], r=[0.09, 0.055, 0.042], k=0.01, color="@body"),
    S("ell", id="crown", c=[0.42, 0.016, 0], r=[0.08, 0.02, 0.026], k=0.008, color="@back"),
    S("ell", id="jaw", c=[0.43, -0.026, 0], r=[0.07, 0.011, 0.024], k=0.006, kc=0.003, color="@pale"),
    gape(st, [(0.508, -0.008), (0.49, -0.011), (0.44, -0.016), (0.38, -0.022), (0.355, -0.026)], 0.0065),
    S("tube", id="line", pts=[[0.28, 0.05, 0.046, 0.0015], [0.12, 0.06, 0.051, 0.0015], [-0.05, 0.045, 0.044, 0.0014], [-0.2, 0.02, 0.025, 0.0013], [-0.3, 0.008, 0.017, 0.0012]], k=0.001, kc=0.001, color="@line", op="paint", mirror=True),
    # the FANGS: a pair at the front of each jaw
    S("horn", id="fangU", pts=[[0.48, -0.008, surf_z(st, 0.48, -0.008, 0.008), 0.004], [0.481, -0.015, surf_z(st, 0.48, -0.008, 0.008), 0.003], [0.482, -0.024, surf_z(st, 0.48, -0.008, 0.008), 0]], color="@tooth", mirror=True),
    S("horn", id="fangL", pts=[[0.46, -0.024, surf_z(st, 0.46, -0.024, 0.008), 0.004], [0.461, -0.018, surf_z(st, 0.46, -0.024, 0.008), 0.003], [0.462, -0.009, surf_z(st, 0.46, -0.024, 0.008), 0]], color="@tooth", mirror=True),
]
sh += bars([0.25, 0.17, 0.09, 0.01, -0.07, -0.145, -0.215, -0.28], 0.08, 0.075, 0.022, taper=[.8, 1, 1, 1, 1, .9, .8, .6], kc=0.022)
# fins: two dorsals close together (the first spiny), anal, pelvics under the pectorals, a forked tail
d1 = [[0.24, 0.082, 0], [0.225, 0.17, 0], [0.2, 0.162, 0], [0.18, 0.19, 0], [0.15, 0.176, 0], [0.12, 0.19, 0], [0.09, 0.17, 0],
      [0.06, 0.172, 0], [0.035, 0.14, 0], [0.02, 0.11, 0], [0.012, 0.09, 0], [0.13, 0.094, 0]]
sh += F(d1, "@fin", "dorsal", bone=bone, smooth=0, pat="trout", frame={"o": [0.1, -0.6, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.055})
sh += F([[0.005, 0.088, 0], [-0.01, 0.17, 0], [-0.06, 0.168, 0], [-0.12, 0.14, 0], [-0.17, 0.1, 0], [-0.18, 0.05, 0], [-0.1, 0.07, 0]], "@fin", "dorsal2", bone=bone,
        pat="trout", frame={"o": [-0.05, -0.6, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.055})
sh += F([[-0.07, -0.06, 0], [-0.09, -0.13, 0], [-0.13, -0.13, 0], [-0.18, -0.085, 0], [-0.19, -0.04, 0], [-0.13, -0.05, 0]], "@fin2", "anal", bone=bone)
sh += F([[0.25, -0.062, 0.018], [0.21, -0.066, 0.022], [0.14, -0.125, 0.04], [0.17, -0.135, 0.036], [0.22, -0.095, 0.026]], "@fin2", "pelvic", mirror=True)
sh += F([[0.27, -0.02, 0.042], [0.262, -0.04, 0.044], [0.18, -0.06, 0.08], [0.165, -0.035, 0.084], [0.195, -0.008, 0.075], [0.255, 0.0, 0.046]], "@fin2", "pectoral", mirror=True)
sh += F([[-0.315, 0.028, 0], [-0.39, 0.085, 0], [-0.475, 0.13, 0], [-0.5, 0.11, 0], [-0.445, 0.0, 0], [-0.5, -0.11, 0], [-0.475, -0.13, 0],
         [-0.39, -0.085, 0], [-0.315, -0.024, 0]], "@tail", "caudal", bone="tail", pat="trout", frame={"o": [-0.4, -0.8, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.055})
eyes = {"at": [0.395, 0.028, 0.028], "from": [0.38, 0.022, 0], "r": 0.02, "color": "#1a1c1c", "iris": "#a4b0ac", "pupil": "round", "lid": "@body", "sink": 0.35, "bone": "body"}

R = swimmer_rig(L, XM, XS, XT, 1.6, 0.08)
d = {
    "name": "zander",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/zander.py): a zander (pike-perch), 65 cm -- long and slender (its depth a fifth of its "
              "length), a long pointed head, the wide gape reaching back behind the eye, a pair of FANGS at the front of each jaw (`horn`s), the big GLASSY eye "
              "(milky silver: the tapetum of a twilight hunter); two dorsal fins close together, the first SPINY (notched between its spines), both and the tail "
              "speckled in rows of dark spots; 8 diffuse dark SADDLE bars on a grey-green back over silver-white flanks; the lower fins pale grey-yellow; small "
              "rowed scales, the lateral line painted. Each fin is one membrane sheet. A SWIMMER (the fish's plumbing).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.5, 1.8], "speed": [0.3, 1.0], "hz": 1.6}},
    "colors": {"body": "#9aa49a", "back": "#4c5a4c", "pale": "#e8eae2", "bar": "#4a5448", "fin": "#8a907e", "fin2": "#c8c4a0", "tail": "#7a8070",
               "gill": "#323a32", "line": "#5a645a", "tooth": "#f0ece0", "dark": "#0e100e"},
    "coats": [{"name": "zander"}, {"name": "zander (greenish, river)", "body": "#8e9a7c", "back": "#424e30", "bar": "#2e3824"},
              {"name": "walleye (golden)", "body": "#b0a060", "back": "#5a5228", "bar": "#3e3818", "fin2": "#d8c070", "tail": "#8a7a48"}],
    "parts": R.parts,
}
write("zander", L, d, sh, eyes, cell=0.0045, shade={"back": "@back", "belly": "@pale", "k": 0.04, "at": -0.015, "mode": "mix", "tol": 0.3})
