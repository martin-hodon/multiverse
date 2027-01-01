# STONE LOACH (Barbatula barbatula), 11 cm. What makes it a loach: a small SLIM bottom fish, round in front and flattened
# toward the tail, a small head with a little UNDERSLUNG mouth ringed by SIX short BARBELS, small eyes set high; rounded
# fins, a nearly square tail; olive-brown, MOTTLED and blotched with dark irregular saddles, a pale belly. It rests on the
# bottom propped on its pectorals.
from flib import *

L = 0.11
XM, XS, XT = -0.04, -0.2, -0.34
bone = bone_by_x(XM, XS, XT)
st = [(0.5, 0.006, -0.018, 0.016), (0.47, 0.022, -0.032, 0.03), (0.42, 0.038, -0.044, 0.042), (0.34, 0.054, -0.054, 0.05),
      (0.24, 0.062, -0.058, 0.052), (0.12, 0.064, -0.058, 0.05), (0.0, 0.062, -0.056, 0.044), (-0.12, 0.056, -0.052, 0.034),
      (-0.24, 0.048, -0.046, 0.024), (-0.33, 0.044, -0.042, 0.016), (-0.36, 0.044, -0.042, 0.014)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.1}
sh = loft(st, 10, bone, "@body", ids="trunk", pat="mottle", frame=FR)
sh += [
    S("ell", id="snout", c=[0.46, 0.0, 0], r=[0.05, 0.026, 0.03], k=0.008, color="@body", pat="mottle", frame=FR),
    S("ell", id="mouth", c=[0.47, -0.03, 0], r=[0.012, 0.005, 0.014], k=0.002, color="@dark", op="sub"),
    S("tube", id="gill", pts=[[0.35, 0.03, hw(0.35) * 0.9, 0.004], [0.34, 0.0, hw(0.34) * 0.98, 0.0045], [0.345, -0.03, hw(0.345) * 0.85, 0.004]], k=0.003, color="@gill", op="sub", mirror=True),
]
# the SIX BARBELS round the mouth: two pairs at the snout's tip, one at the mouth's corners
for i, (x, z, dz, dy) in enumerate([(0.5, 0.008, 0.01, -0.04), (0.495, 0.018, 0.022, -0.036), (0.465, 0.026, 0.036, -0.03)]):
    sh.append(S("horn", id=f"barbel{i}", pts=[[x - 0.004, -0.02, z, 0.0045], [x + 0.008, -0.03, z + dz * 0.5, 0.0035], [x + 0.006, -0.02 + dy, z + dz, 0]], color="@barbel", mirror=True))
# the dark irregular saddles
sh += bars([0.25, 0.16, 0.08, 0.0, -0.08, -0.16, -0.24, -0.31], 0.03, 0.05, 0.024, taper=[.8, 1, .9, 1.1, .9, 1, .9, .8], kc=0.012, depth=0.2)
# fins: the rounded dorsal mid-back, the pelvics under it, the rounded anal, broad low pectorals, a nearly square tail
sh += F([[0.08, top(0.08) - 0.004, 0], [0.07, top(0.07) + 0.08, 0], [0.03, top(0.03) + 0.09, 0], [-0.02, top(-0.02) + 0.05, 0], [-0.04, top(-0.04) - 0.003, 0]], "@fin", "dorsal", bone=bone)
sh += F([[-0.15, bot(-0.15) + 0.004, 0], [-0.16, bot(-0.16) - 0.06, 0], [-0.2, bot(-0.2) - 0.065, 0], [-0.24, bot(-0.24) - 0.03, 0], [-0.25, bot(-0.25) + 0.003, 0]], "@fin", "anal", bone=bone)
sh += F([[0.08, bot(0.08) + 0.004, hw(0.08) * 0.55], [0.06, bot(0.06) + 0.002, hw(0.06) * 0.6], [0.0, bot(0.0) - 0.03, hw(0.0) * 1.3], [0.03, bot(0.03) - 0.035, hw(0.03) * 1.2]], "@fin", "pelvic", mirror=True)
sh += F([[0.33, -0.035, hw(0.33) * 0.9], [0.31, -0.048, hw(0.31) * 0.9], [0.21, -0.07, hw(0.21) + 0.05], [0.2, -0.058, hw(0.2) + 0.055], [0.26, -0.04, hw(0.26) + 0.03]], "@fin", "pectoral", mirror=True)
sh += F([[-0.34, 0.04, 0], [-0.4, 0.075, 0], [-0.49, 0.09, 0], [-0.5, 0.06, 0], [-0.485, 0.0, 0], [-0.5, -0.06, 0], [-0.49, -0.09, 0], [-0.4, -0.075, 0], [-0.34, -0.04, 0]],
        "@tail", "caudal", bone="tail", pat="trout", frame={"o": [-0.4, -0.8, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.06})
eyes = {"at": [0.42, 0.03, hw(0.42) * 0.7], "from": [0.41, 0.02, 0], "r": 0.015, "color": "#0a0806", "iris": "#a88a4a", "pupil": "round", "lid": "@body", "sink": 0.35, "bone": "body"}

R = swimmer_rig(L, XM, XS, XT, 3.0, 0.08, degs=(4, 11, 16))
d = {
    "name": "loach",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/loach.py): a stone loach, 11 cm -- a small SLIM bottom fish, round in front and flattened "
              "toward the tail, a small head with a little UNDERSLUNG mouth ringed by SIX short BARBELS (`horn`s), small eyes set high; a rounded dorsal "
              "mid-back over the pelvics, a rounded anal, broad low pectorals it props itself on, a nearly square spotted tail; olive-brown, MOTTLED (the coat "
              "pattern `mottle`) and blotched with 8 dark irregular saddles, a pale belly. Each fin is one membrane sheet. A SWIMMER that keeps to the "
              "bottom (the fish's plumbing).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [1.0, 2.0], "speed": [0.05, 0.3], "hz": 3.0}},
    "colors": {"body": "#8a7a4e", "back": "#5a4e30", "pale": "#ddd2b0", "bar": "#3e3420", "fin": "#8a7c58", "tail": "#7a6c4a", "barbel": "#c8b490",
               "gill": "#3a3020", "dark": "#0e0a06"},
    "coats": [{"name": "stone loach"}, {"name": "stone loach (dark, stony stream)", "body": "#6a5e3e", "back": "#3e3622", "bar": "#262014"},
              {"name": "spined loach", "body": "#d0c0a0", "back": "#a89070", "bar": "#4a3a22", "pale": "#ece4d0"}],
    "parts": R.parts,
}
write("loach", L, d, sh, eyes, cell=0.0055, shade={"back": "@back", "belly": "@pale", "k": 0.03, "at": -0.01, "mode": "mix", "tol": 0.3})
