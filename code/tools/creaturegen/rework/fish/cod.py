# ATLANTIC COD (Gadus morhua), 1.0 m. What makes it a cod: a heavy body with a big head (a quarter of its length) and
# a pot belly, the upper jaw OVERHANGING the lower, a single fleshy BARBEL on the chin; THREE rounded dorsal fins and
# TWO anal fins, the pelvics thin and forward (under the throat), a nearly SQUARE tail; olive-brown to grey-green,
# densely speckled, and the PALE LATERAL LINE arching high over the pectoral, then straight to the tail.
from flib import *

L = 1.0
XM, XS, XT = -0.05, -0.2, -0.32
bone = bone_by_x(XM, XS, XT)
st = [(0.5, 0.008, -0.022, 0.012), (0.47, 0.034, -0.046, 0.03), (0.42, 0.06, -0.072, 0.05), (0.34, 0.086, -0.098, 0.066),
      (0.24, 0.1, -0.112, 0.074), (0.12, 0.103, -0.112, 0.073), (0.0, 0.094, -0.098, 0.065), (-0.12, 0.074, -0.074, 0.049),
      (-0.22, 0.05, -0.048, 0.031), (-0.3, 0.036, -0.034, 0.02), (-0.335, 0.034, -0.032, 0.017)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.09}
sh = loft(st, 11, bone, "@body", ids="trunk", pat="mottle", frame=FR)
sh += [
    S("ell", id="cheek", c=[0.36, -0.016, 0], r=[0.09, 0.07, 0.058], k=0.012, color="@body", pat="mottle", frame=FR),
    S("ell", id="snout", c=[0.45, 0.01, 0], r=[0.06, 0.03, 0.03], k=0.01, color="@back", pat="mottle", frame=FR),     # (the upper jaw, overhanging)
    S("ell", id="jaw", c=[0.43, -0.04, 0], r=[0.06, 0.016, 0.034], k=0.008, kc=0.004, color="@pale"),
    gape(st, [(0.49, -0.018), (0.47, -0.021), (0.43, -0.026), (0.39, -0.03), (0.37, -0.033)], 0.0075, inset=1.02),
    S("tube", id="gill", pts=[[0.31, 0.07, hw(0.31) * 0.8, 0.004], [0.28, 0.025, hw(0.28) * 0.98, 0.0045], [0.272, -0.025, hw(0.272) * 0.98, 0.0045],
                              [0.282, -0.07, hw(0.282) * 0.8, 0.004], [0.3, -0.09, hw(0.3) * 0.5, 0.0035]], k=0.003, color="@gill", op="sub", mirror=True),
    # the chin BARBEL
    S("horn", id="barbel", pts=[[0.445, -0.05, 0, 0.0035], [0.44, -0.062, 0, 0.003], [0.43, -0.075, 0, 0.002], [0.418, -0.084, 0, 0]], color="@pale"),
    # the PALE LATERAL LINE: arching high over the pectoral, then straight back
    S("tube", id="line", pts=[[0.29, 0.05, hw(0.29) * 0.88, 0.0035], [0.2, 0.068, hw(0.2) * 0.8, 0.0035], [0.08, 0.06, hw(0.08) * 0.88, 0.0035],
                              [-0.03, 0.03, hw(-0.03) * 0.97, 0.0032], [-0.18, 0.006, hw(-0.18), 0.003], [-0.32, 0.002, hw(-0.32), 0.0025]], k=0.001, kc=0.003, color="@line", op="paint", mirror=True),
]
# fins: three rounded dorsals, two anals, thin forward pelvics, broad pectorals, a nearly square tail
def dors(x0, x1, h, id):
    xm = x0 - (x0 - x1) * 0.4
    return F([[x0, top(x0) - 0.004, 0], [x0 - 0.01, top(x0) + h * 0.8, 0], [xm, top(xm) + h, 0], [x1 + 0.015, top(x1) + h * 0.5, 0], [x1, top(x1) - 0.004, 0]], "@fin", id, bone=bone)
def anal(x0, x1, h, id):
    xm = x0 - (x0 - x1) * 0.4
    return F([[x0, bot(x0) + 0.004, 0], [x0 - 0.012, bot(x0) - h * 0.8, 0], [xm, bot(xm) - h, 0], [x1 + 0.015, bot(x1) - h * 0.5, 0], [x1, bot(x1) + 0.004, 0]], "@fin", id, bone=bone)
sh += dors(0.22, 0.09, 0.1, "dorsal") + dors(0.06, -0.11, 0.085, "dorsal2") + dors(-0.14, -0.27, 0.07, "dorsal3")
sh += anal(0.02, -0.13, 0.075, "anal") + anal(-0.16, -0.27, 0.065, "anal2")
sh += F([[0.33, bot(0.33) + 0.006, hw(0.33) * 0.3], [0.315, bot(0.315) + 0.004, hw(0.315) * 0.35], [0.25, bot(0.25) - 0.07, hw(0.25) * 0.5], [0.27, bot(0.27) - 0.05, hw(0.27) * 0.45]], "@fin", "pelvic", mirror=True)
sh += F([[0.27, -0.02, hw(0.27) * 0.95], [0.265, -0.05, hw(0.265) * 0.95], [0.17, -0.08, hw(0.17) * 1.35], [0.15, -0.045, hw(0.15) * 1.4], [0.18, -0.01, hw(0.18) * 1.3]], "@fin", "pectoral", mirror=True)
sh += F([[-0.315, 0.03, 0], [-0.4, 0.095, 0], [-0.49, 0.13, 0], [-0.5, 0.115, 0], [-0.49, 0.0, 0], [-0.5, -0.115, 0], [-0.49, -0.13, 0], [-0.4, -0.095, 0], [-0.315, -0.03, 0]],
        "@tail", "caudal", bone="tail")
eyes = {"at": [0.405, 0.04, hw(0.405) * 0.85], "from": [0.39, 0.035, 0], "r": 0.017, "color": "#0a0a06", "iris": "#a89a60", "pupil": "round", "lid": "@body", "sink": 0.35, "bone": "body"}

R = swimmer_rig(L, XM, XS, XT, 1.3, 0.1, degs=(3, 8, 13))
d = {
    "name": "cod",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/cod.py): an Atlantic cod, 1 m -- a heavy body with a big head (a quarter of its length) "
              "and a pot belly; the upper jaw OVERHANGING the lower, a single fleshy BARBEL on the chin (a `horn`); THREE rounded dorsal fins and TWO anal "
              "fins, thin pelvics far forward under the throat, broad pectorals, a nearly SQUARE tail; olive-brown, densely mottled and speckled (the coat "
              "pattern `mottle`), a cream belly, and the PALE LATERAL LINE arching high over the pectoral, then running straight to the tail. Each fin is one "
              "membrane sheet. A SWIMMER (the fish's plumbing).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.6, 2.0], "speed": [0.3, 0.9], "hz": 1.3}},
    "colors": {"body": "#8e8458", "back": "#5a5232", "pale": "#ece6d2", "fin": "#7a7050", "tail": "#6a6044", "gill": "#3e3a24", "line": "#ece4c8", "dark": "#0e0c08"},
    "coats": [{"name": "Atlantic cod (olive)"}, {"name": "cod (red, kelp)", "body": "#9a6a48", "back": "#6a4228", "fin": "#8a5a3a", "tail": "#7a4a30"},
              {"name": "cod (grey-green, open sea)", "body": "#8a907a", "back": "#4e5648", "fin": "#7a8070", "tail": "#626a5c"}],
    "parts": R.parts,
}
write("cod", L, d, sh, eyes, cell=0.00756, shade={"back": "@back", "belly": "@pale", "k": 0.04, "at": -0.02, "mode": "mix", "tol": 0.3})
