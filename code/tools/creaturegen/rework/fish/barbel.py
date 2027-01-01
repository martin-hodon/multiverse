# COMMON BARBEL (Barbus barbus), 60 cm. What makes it a barbel, not a carp: LONG and low with a FLAT BELLY (a bottom
# feeder's) and a gently arched back, a long pointed snout over an UNDERSLUNG mouth with thick fleshy lips and FOUR
# BARBELS (a short pair at the snout, a longer pair at the mouth's corners); a short high dorsal with a stiff serrated
# first ray; bronze-olive above, golden flanks, a pale belly, the lower fins and the tail's lower lobe orange-red.
from flib import *

L = 0.6
XM, XS, XT = -0.06, -0.21, -0.32
bone = bone_by_x(XM, XS, XT)
st = [(0.5, 0.002, -0.014, 0.008), (0.47, 0.016, -0.028, 0.019), (0.42, 0.036, -0.044, 0.032), (0.34, 0.06, -0.058, 0.045),
      (0.24, 0.08, -0.064, 0.052), (0.12, 0.09, -0.066, 0.054), (0.0, 0.086, -0.064, 0.051), (-0.12, 0.07, -0.054, 0.04),
      (-0.22, 0.046, -0.038, 0.026), (-0.3, 0.032, -0.028, 0.016), (-0.335, 0.03, -0.026, 0.014)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.27}
sh = loft(st, 11, bone, "@body", ids="trunk", pat="rowscales", frame=FR, pat_x=0.32)
sh += [
    S("ell", id="cheek", c=[0.37, -0.01, 0], r=[0.085, 0.05, 0.042], k=0.01, color="@body"),
    S("ell", id="snout", c=[0.45, 0.004, 0], r=[0.06, 0.022, 0.022], k=0.008, color="@back"),
    # the underslung mouth: thick fleshy lips under the snout's tip
    S("ell", id="lips", c=[0.465, -0.024, 0], r=[0.022, 0.009, 0.016], k=0.004, kc=0.002, color="@lip"),
    S("ell", id="mouth", c=[0.468, -0.03, 0], r=[0.012, 0.004, 0.011], k=0.002, color="@dark", op="sub"),
    S("tube", id="gill", pts=[[0.32, 0.055, hw(0.32) * 0.8, 0.0035], [0.29, 0.02, hw(0.29) * 0.98, 0.004], [0.284, -0.02, hw(0.284) * 0.98, 0.004],
                              [0.295, -0.045, hw(0.295) * 0.8, 0.0035], [0.31, -0.055, hw(0.31) * 0.5, 0.003]], k=0.003, color="@gill", op="sub", mirror=True),
    # the FOUR BARBELS: a short pair from the snout, a longer pair from the mouth's corners
    S("horn", id="barbelU", pts=[[0.488, -0.012, 0.008, 0.003], [0.497, -0.022, 0.014, 0.0025], [0.5, -0.034, 0.018, 0]], color="@lip", mirror=True),
    S("horn", id="barbelL", pts=[[0.455, -0.026, 0.014, 0.0032], [0.458, -0.038, 0.022, 0.0028], [0.45, -0.052, 0.028, 0.002], [0.438, -0.06, 0.03, 0]], color="@lip", mirror=True),
    S("tube", id="line", pts=[[0.28, 0.03, hw(0.28) * 0.97, 0.0016], [0.1, 0.022, hw(0.1), 0.0016], [-0.1, 0.012, hw(-0.1), 0.0015], [-0.3, 0.004, hw(-0.3), 0.0013]],
      k=0.001, kc=0.0015, color="@line", op="paint", mirror=True),
]
# fins: a short high dorsal (its first ray a stiff serrated spine), the pelvics under it, a small anal, low pectorals,
# a forked tail
sh += F([[0.08, top(0.08) - 0.004, 0], [0.07, top(0.07) + 0.12, 0], [0.04, top(0.04) + 0.1, 0], [-0.03, top(-0.03) + 0.04, 0], [-0.05, top(-0.05) - 0.004, 0]], "@fin", "dorsal", bone=bone)
sh += [S("horn", id="spine", pts=[[0.078, top(0.078) - 0.006, 0, 0.0035], [0.074, top(0.074) + 0.06, 0, 0.0025], [0.07, top(0.07) + 0.12, 0, 0]], color="@fin")]
sh += F([[-0.14, bot(-0.14) + 0.004, 0], [-0.15, bot(-0.15) - 0.075, 0], [-0.18, bot(-0.18) - 0.07, 0], [-0.23, bot(-0.23) - 0.02, 0], [-0.24, bot(-0.24) + 0.003, 0]], "@fin2", "anal", bone=bone)
sh += F([[0.06, bot(0.06) + 0.004, hw(0.06) * 0.5], [0.04, bot(0.04) + 0.002, hw(0.04) * 0.55], [-0.04, bot(-0.04) - 0.03, hw(-0.04) * 1.2], [-0.015, bot(-0.015) - 0.036, hw(-0.015) * 1.1]], "@fin2", "pelvic", mirror=True)
sh += F([[0.29, -0.035, hw(0.29) * 0.9], [0.285, -0.052, hw(0.285) * 0.9], [0.19, -0.07, hw(0.19) * 1.5], [0.18, -0.058, hw(0.18) * 1.5], [0.22, -0.04, hw(0.22) * 1.2]], "@fin2", "pectoral", mirror=True)
sh += F([[-0.315, 0.026, 0], [-0.39, 0.075, 0], [-0.475, 0.13, 0], [-0.5, 0.122, 0], [-0.455, 0.04, 0], [-0.43, 0.0, 0]], "@tail", "caudal", bone="tail")
sh += F([[-0.43, 0.0, 0], [-0.455, -0.04, 0], [-0.5, -0.122, 0], [-0.475, -0.13, 0], [-0.39, -0.075, 0], [-0.315, -0.024, 0], [-0.315, 0.026, 0]], "@fin2", "caudalL", bone="tail")
eyes = {"at": [0.405, 0.03, hw(0.405) * 0.9], "from": [0.39, 0.025, 0], "r": 0.014, "color": "#0a0806", "iris": "#c8a050", "pupil": "round", "lid": "@body", "sink": 0.35, "bone": "body"}

R = swimmer_rig(L, XM, XS, XT, 1.6, 0.08)
d = {
    "name": "barbel",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/barbel.py): a common barbel, 60 cm -- LONG and low with a FLAT BELLY and a gently arched "
              "back, a long pointed snout over an UNDERSLUNG mouth with thick fleshy lips and FOUR BARBELS (`horn`s: a short pair at the snout, a longer pair "
              "at the mouth's corners); a short high dorsal with a stiff serrated first ray, pelvics under it, a small anal, low pectorals, a forked tail; "
              "bronze-olive above, golden flanks over rowed scales, a pale belly, the pectorals, pelvics, anal and the tail's LOWER lobe orange-red. Each fin "
              "is one membrane sheet. A SWIMMER (the fish's plumbing; it keeps low, near the bottom).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.9, 2.0], "speed": [0.3, 0.9], "hz": 1.6}},
    "colors": {"body": "#a8925a", "back": "#56502e", "pale": "#ece0c0", "lip": "#d8b890", "fin": "#7a6a40", "fin2": "#c8683a", "tail": "#7a6640",
               "gill": "#4a4024", "line": "#6a5a34", "dark": "#120e08"},
    "coats": [{"name": "common barbel"}, {"name": "barbel (dark, river)", "body": "#7a7444", "back": "#3e3a20"},
              {"name": "barbel (golden)", "body": "#c0a058", "back": "#6a5a2a", "fin2": "#d8783a"}],
    "parts": R.parts,
}
write("barbel", L, d, sh, eyes, cell=0.0042, shade={"back": "@back", "belly": "@pale", "k": 0.035, "at": -0.01, "mode": "mix", "tol": 0.3})
