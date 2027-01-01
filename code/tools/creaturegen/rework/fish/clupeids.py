# THE SMALL SILVER SCHOOLING FISH: herring, sprat, anchovy (one family script, a table below). All three: ONE soft dorsal
# fin in the middle of the back, no spines, small pelvics, a low anal, a deeply FORKED tail, big loose silver scales,
# a dark back over mirror-silver flanks. What tells them apart:
#   HERRING (Clupea harengus), 30 cm: slender (depth ~a fifth), the lower jaw jutting a little, an upturned mouth, the
#     dorsal over the pelvics, a blue-green back.
#   SPRAT (Sprattus sprattus), 13 cm: smaller and DEEPER-bellied, the belly a sharp saw-edged KEEL of scutes, the pelvics
#     ahead of the dorsal's start, a greener back.
#   ANCHOVY (Engraulis encrasicolus), 15 cm: slender and round, a pointed snout OVERHANGING a long underslung jaw, the
#     huge gape running far back behind the eye, a bright SILVER STRIPE along the flank, a translucent green back.
# python3 clupeids.py [herring|sprat|anchovy ...]
import sys
from flib import *

SPEC = {
    "herring": dict(L=0.3, hz=3.0,
        st=[(0.5, 0.006, -0.008, 0.005), (0.47, 0.022, -0.026, 0.016), (0.42, 0.042, -0.046, 0.028), (0.34, 0.066, -0.068, 0.04),
            (0.24, 0.08, -0.084, 0.046), (0.12, 0.084, -0.09, 0.047), (0.0, 0.078, -0.084, 0.043), (-0.12, 0.06, -0.064, 0.033),
            (-0.22, 0.036, -0.038, 0.021), (-0.3, 0.022, -0.022, 0.012), (-0.335, 0.02, -0.02, 0.01)],
        dorsal=0.06, pelvic=0.03, jaw="under", keel=False, stripe=False,
        colors={"body": "#c8d2d8", "back": "#2e5a72", "pale": "#f2f4f4", "fin": "#a0acb4", "tail": "#5a7080", "gill": "#6a7880", "dark": "#0a0e12", "lip": "#dde2e4"},
        coats=[{"name": "Atlantic herring"}, {"name": "Baltic herring", "back": "#3a6070", "body": "#c0c8c8"}, {"name": "herring (greener back)", "back": "#2e6060"}],
        about="an Atlantic herring, 30 cm -- slender (its depth a fifth of its length), the lower jaw jutting a little in an upturned mouth, a big eye; "
              "ONE soft dorsal fin over the pelvics, a low anal, a deeply FORKED tail; big loose silver scales (`rowscales`), the back dark blue-green over "
              "mirror-silver flanks and a white belly"),
    "sprat": dict(L=0.13, hz=4.5,
        st=[(0.5, 0.004, -0.01, 0.005), (0.47, 0.022, -0.03, 0.015), (0.42, 0.044, -0.056, 0.026), (0.34, 0.07, -0.086, 0.036),
            (0.24, 0.084, -0.106, 0.04), (0.12, 0.088, -0.11, 0.04), (0.0, 0.082, -0.1, 0.036), (-0.12, 0.064, -0.074, 0.028),
            (-0.22, 0.038, -0.042, 0.018), (-0.3, 0.022, -0.024, 0.011), (-0.335, 0.02, -0.021, 0.009)],
        dorsal=0.02, pelvic=0.08, jaw="under", keel=True, stripe=False,
        colors={"body": "#ccd4d4", "back": "#3a6460", "pale": "#f4f4f2", "fin": "#a8b0b0", "tail": "#6a7a78", "gill": "#6a7878", "dark": "#0a0e0e", "lip": "#e0e4e2", "keel": "#e8ecec"},
        coats=[{"name": "sprat"}, {"name": "sprat (bluer)", "back": "#345870"}, {"name": "sprat (golden, smoked)", "body": "#c8a860", "back": "#7a5a2a", "pale": "#d8c080"}],
        about="a sprat, 13 cm -- a little herring but DEEPER-bellied, the belly a sharp saw-edged KEEL of scutes (painted pale along the ventral ridge), the "
              "lower jaw jutting a little, a big eye; ONE soft dorsal fin a little behind the pelvics' start, a low anal, a deeply FORKED tail; big loose silver "
              "scales (`rowscales`), a green-grey back over silver flanks"),
    "anchovy": dict(L=0.15, hz=4.5,
        st=[(0.5, 0.008, -0.004, 0.005), (0.47, 0.02, -0.018, 0.014), (0.42, 0.036, -0.036, 0.025), (0.34, 0.054, -0.054, 0.036),
            (0.24, 0.064, -0.064, 0.042), (0.12, 0.066, -0.066, 0.043), (0.0, 0.062, -0.062, 0.04), (-0.12, 0.05, -0.05, 0.031),
            (-0.22, 0.032, -0.032, 0.02), (-0.3, 0.02, -0.02, 0.012), (-0.335, 0.018, -0.018, 0.01)],
        dorsal=0.05, pelvic=0.08, jaw="over", keel=False, stripe=True,
        colors={"body": "#a8b8b2", "back": "#3a6a6a", "pale": "#eef0ee", "fin": "#b0bcbc", "tail": "#6a8080", "gill": "#6a7a7a", "dark": "#0a0e0e", "lip": "#d8e0e0", "stripe": "#f8fcff"},
        coats=[{"name": "European anchovy"}, {"name": "anchovy (bluer)", "back": "#2e5a72"}, {"name": "Pacific anchovy", "back": "#3a5e78", "body": "#b4c0c8"}],
        about="a European anchovy, 15 cm -- slender and round, a pointed snout OVERHANGING the long underslung lower jaw, the huge gape running far back behind "
              "the big eye; ONE soft dorsal fin mid-back, small pelvics, a low anal, a deeply FORKED tail; a bright SILVER STRIPE along the flank (painted), "
              "a translucent blue-green back over silver"),
}


def build(name):
    sp = SPEC[name]; st = sp["st"]; L = sp["L"]
    XM, XS, XT = -0.06, -0.21, -0.315
    bone = bone_by_x(XM, XS, XT)
    top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
    FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.3}      # (big loose scales: ~45 along the flank)
    sh = loft(st, 11, bone, "@body", ids="trunk", pat="rowscales", frame=FR, pat_x=0.3)
    sh += [
        S("ell", id="cheek", c=[0.36, -0.01, 0], r=[0.08, 0.055, 0.036], k=0.01, color="@body"),
        S("tube", id="gill", pts=[[0.32, 0.05, hw(0.32) * 0.8, 0.0035], [0.29, 0.015, hw(0.29) * 0.97, 0.004], [0.284, -0.025, hw(0.284) * 0.97, 0.004],
                                  [0.295, -0.055, hw(0.295) * 0.85, 0.0035], [0.315, -0.07, hw(0.315) * 0.6, 0.003]], k=0.003, color="@gill", op="sub", mirror=True),
    ]
    if sp["jaw"] == "under":   # (herring, sprat: the lower jaw a little past the upper, the mouth tilted up)
        sh += [S("ell", id="jaw", c=[0.455, -0.012, 0], r=[0.05, 0.012, 0.016], k=0.006, kc=0.003, color="@lip"),
               S("ell", id="chin", c=[0.5, 0.0, 0], r=[0.01, 0.007, 0.006], k=0.004, color="@lip"),
               gape(st, [(0.505, 0.004), (0.485, 0.002), (0.455, -0.004), (0.425, -0.012)], 0.0065, inset=1.0)]
    else:                      # (anchovy: the snout a rounded point over the long jaw, the gape back past the eye)
        sh += [S("ell", id="snout", c=[0.47, 0.008, 0], r=[0.04, 0.014, 0.014], k=0.006, color="@back"),
               S("ell", id="jaw", c=[0.42, -0.024, 0], r=[0.07, 0.009, 0.022], k=0.005, kc=0.003, color="@lip"),
               gape(st, [(0.492, -0.006), (0.46, -0.014), (0.42, -0.019), (0.37, -0.024), (0.335, -0.03)], 0.0065, inset=1.0)]
    if sp["keel"]:             # (the sprat's saw-edged belly: a pale keel of scutes from the throat to the anal)
        sh += [S("tube", id="keel", pts=[[0.3, bot(0.3) + 0.004, 0, 0.004], [0.15, bot(0.15) + 0.002, 0, 0.005], [0.0, bot(0.0) + 0.002, 0, 0.005], [-0.1, bot(-0.1) + 0.004, 0, 0.003]],
                 k=0.003, color="@keel")]
        sh += F([[0.3, bot(0.3) + 0.004, 0]] + [[x - 0.012, bot(x) - 0.008, 0] for x in [0.26, 0.2, 0.14, 0.08, 0.02, -0.04]] + [[-0.1, bot(-0.1) + 0.004, 0]] +
                [[x, bot(x) + 0.006, 0] for x in [-0.04, 0.08, 0.2]], "@keel", "scutes", bone=bone, smooth=0, rays=False)
    if sp["stripe"]:
        sh += [S("tube", id="stripe", pts=[[0.28, 0.006, hw(0.28), 0.01], [0.12, 0.004, hw(0.12), 0.012], [-0.05, 0.002, hw(-0.05), 0.011], [-0.2, 0.0, hw(-0.2), 0.008], [-0.3, 0.0, hw(-0.3), 0.006]],
                 k=0.002, kc=0.004, color="@stripe", op="paint", mirror=True)]
    # fins: ONE dorsal (soft, a triangle with a straight margin), pelvics, anal, low pectorals, a deeply forked tail
    xd = sp["dorsal"]
    sh += F([[xd + 0.06, top(xd + 0.06) - 0.004, 0], [xd + 0.045, top(xd + 0.045) + 0.1, 0], [xd + 0.02, top(xd + 0.02) + 0.095, 0], [xd - 0.07, top(xd - 0.07) + 0.03, 0],
             [xd - 0.08, top(xd - 0.08) - 0.004, 0]], "@fin", "dorsal", bone=bone)
    xp = sp["pelvic"]
    sh += F([[xp + 0.02, bot(xp + 0.02) + 0.004, hw(xp) * 0.4], [xp - 0.0, bot(xp) + 0.002, hw(xp) * 0.45], [xp - 0.055, bot(xp) - 0.026, hw(xp) * 0.8],
             [xp - 0.035, bot(xp) - 0.03, hw(xp) * 0.7]], "@fin", "pelvic", mirror=True)
    sh += F([[-0.13, bot(-0.13) + 0.004, 0], [-0.14, bot(-0.14) - 0.045, 0], [-0.17, bot(-0.17) - 0.04, 0], [-0.25, bot(-0.25) - 0.014, 0], [-0.26, bot(-0.26) + 0.003, 0]],
            "@fin", "anal", bone=bone)
    sh += F([[0.29, -0.04, hw(0.29) * 0.95], [0.285, -0.06, hw(0.285) * 0.95], [0.19, -0.085, hw(0.2) * 1.3], [0.2, -0.07, hw(0.2) * 1.3]], "@fin", "pectoral", mirror=True)
    sh += F([[-0.31, 0.016, 0], [-0.38, 0.07, 0], [-0.47, 0.145, 0], [-0.5, 0.14, 0], [-0.45, 0.05, 0], [-0.41, 0.0, 0], [-0.45, -0.05, 0],
             [-0.5, -0.14, 0], [-0.47, -0.145, 0], [-0.38, -0.07, 0], [-0.31, -0.016, 0]], "@tail", "caudal", bone="tail", smooth=0)
    ex = 0.42 if sp["jaw"] == "under" else 0.43
    eyes = {"at": [ex, 0.01, hw(ex) * 0.95], "from": [ex - 0.015, 0.008, 0], "r": 0.021, "color": "#080a0a", "iris": "#8a948e", "pupil": "round", "lid": "@body", "sink": 0.35, "bone": "body"}
    R = swimmer_rig(L, XM, XS, XT, sp["hz"], 0.08, degs=(2, 8, 16))
    d = {
        "name": name,
        "_about": f"SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/clupeids.py): {sp['about']}. Each fin is one membrane sheet. A schooling SWIMMER (the fish's plumbing).",
        "kind": "parts",
        "facet": False,
        "flags": {"fly": {"alt": [0.3, 1.4], "speed": [0.5, 1.4], "hz": sp["hz"]}},
        "colors": sp["colors"],
        "coats": sp["coats"],
        "parts": R.parts,
    }
    write(name, L, d, sh, eyes, cell=0.0045, shade={"back": "@back", "belly": "@pale", "k": 0.03, "at": 0.01, "mode": "mix", "tol": 0.3})


for n in (sys.argv[1:] or list(SPEC)): build(n)
