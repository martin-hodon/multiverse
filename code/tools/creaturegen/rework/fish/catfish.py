# WELS CATFISH (Silurus glanis), 2.2 m. What makes it a wels: a HUGE BROAD FLAT HEAD and a wide gaping mouth across its
# front, tiny eyes set far forward, TWO VERY LONG WHISKERS from the upper jaw and four short ones under the chin; a
# scaleless slimy body, round in front and squeezed flat toward the tail; a TINY dorsal fin, a VERY LONG ANAL FIN from
# mid-body almost to the small rounded tail; dark olive-black above, marbled sides, a pale mottled belly.
from flib import *

L = 2.2
XM, XS, XT = -0.06, -0.22, -0.38
bone = bone_by_x(XM, XS, XT)
st = [(0.5, 0.006, -0.024, 0.034), (0.48, 0.022, -0.038, 0.054), (0.44, 0.036, -0.05, 0.068), (0.38, 0.05, -0.058, 0.075),
      (0.3, 0.06, -0.066, 0.075), (0.18, 0.066, -0.07, 0.066), (0.05, 0.064, -0.068, 0.054), (-0.1, 0.056, -0.062, 0.04),
      (-0.22, 0.046, -0.05, 0.028), (-0.32, 0.034, -0.036, 0.016), (-0.4, 0.024, -0.024, 0.01), (-0.43, 0.02, -0.02, 0.008)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.11}
sh = loft(st, 12, bone, "@body", ids="trunk", pat="mottle", frame=FR)
sh += [
    S("ell", id="crown", c=[0.42, 0.02, 0], r=[0.08, 0.022, 0.06], k=0.012, color="@back", pat="mottle", frame=FR),   # (the broad flat top of the head)
    S("ell", id="jaw", c=[0.45, -0.034, 0], r=[0.065, 0.016, 0.062], k=0.01, kc=0.005, color="@pale"),               # (the lower jaw, a little past the upper)
    # the WIDE MOUTH across the front of the head: a slot back to its corners under the eyes
    S("ell", id="mouth", c=[0.515, -0.016, 0], r=[0.07, 0.006, 0.056], k=0.002, color="@dark", op="sub"),
    S("tube", id="gill", pts=[[0.32, 0.02, hw(0.32) * 0.98, 0.004], [0.316, -0.02, hw(0.316) * 0.98, 0.0045], [0.32, -0.05, hw(0.32) * 0.7, 0.004]], k=0.003, color="@gill", op="sub", mirror=True),
    # the WHISKERS: one very long pair from the corners of the upper jaw, sweeping out and back; four short ones on the chin
    S("horn", id="whisker", pts=[[0.47, -0.004, 0.05, 0.006], [0.49, -0.006, 0.1, 0.0045], [0.46, -0.02, 0.17, 0.0035], [0.38, -0.05, 0.22, 0.0025],
                                 [0.28, -0.08, 0.24, 0.0015], [0.2, -0.1, 0.25, 0]], color="@barbel", mirror=True),
    S("horn", id="chinA", pts=[[0.48, -0.044, 0.012, 0.0035], [0.48, -0.062, 0.016, 0.0025], [0.47, -0.08, 0.02, 0]], color="@barbel2", mirror=True),
    S("horn", id="chinB", pts=[[0.47, -0.044, 0.03, 0.0035], [0.468, -0.06, 0.038, 0.0025], [0.455, -0.075, 0.045, 0]], color="@barbel2", mirror=True),
]
# fins: the TINY dorsal, the LONG ANAL running almost to the tail, the small rounded tail, pectorals with a stout spine,
# small pelvics
sh += F([[0.16, top(0.16) - 0.004, 0], [0.15, top(0.15) + 0.04, 0], [0.12, top(0.12) + 0.035, 0], [0.1, top(0.1) - 0.003, 0]], "@fin", "dorsal", bone=bone)
anal = [[0.02, bot(0.02) + 0.005, 0], [0.0, bot(0.0) - 0.035, 0], [-0.15, bot(-0.15) - 0.045, 0], [-0.3, bot(-0.3) - 0.044, 0], [-0.4, bot(-0.4) - 0.034, 0],
        [-0.42, bot(-0.42) + 0.002, 0], [-0.3, bot(-0.3) + 0.004, 0], [-0.15, bot(-0.15) + 0.004, 0]]
sh += F(anal, "@fin", "anal", bone=bone)
sh += F([[-0.41, 0.02, 0], [-0.45, 0.05, 0], [-0.49, 0.045, 0], [-0.5, 0.0, 0], [-0.49, -0.04, 0], [-0.45, -0.045, 0], [-0.41, -0.018, 0]], "@tail", "caudal", bone="tail")
sh += F([[0.3, -0.045, hw(0.3) * 0.92], [0.29, -0.06, hw(0.29) * 0.9], [0.21, -0.075, hw(0.21) + 0.05], [0.19, -0.06, hw(0.19) + 0.05], [0.24, -0.048, hw(0.24) + 0.03]], "@fin", "pectoral", mirror=True)
sh += F([[0.04, bot(0.04) + 0.004, hw(0.04) * 0.5], [0.02, bot(0.02) + 0.002, hw(0.02) * 0.55], [-0.04, bot(-0.04) - 0.025, hw(-0.04) * 1.1], [-0.02, bot(-0.02) - 0.03, hw(-0.02)]], "@fin", "pelvic", mirror=True)
eyes = {"at": [0.445, 0.028, hw(0.445) * 0.78], "from": [0.44, 0.02, 0], "r": 0.0065, "color": "#0a0a06", "iris": "#a8984a", "pupil": "round", "lid": "@body", "sink": 0.35, "bone": "body"}

R = swimmer_rig(L, XM, XS, XT, 0.9, 0.06, degs=(3, 8, 13))
d = {
    "name": "catfish",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/catfish.py): a wels catfish, 2.2 m -- a HUGE BROAD FLAT HEAD with a wide mouth gaping across "
              "its front (the lower jaw a little past the upper), tiny eyes set far forward, TWO VERY LONG WHISKERS sweeping out and back from the corners of the "
              "upper jaw and four short ones under the chin (`horn`s); a scaleless body, round in front and squeezed flat toward the tail; a TINY dorsal fin, "
              "a VERY LONG ANAL FIN from mid-body almost to the small rounded tail, pectorals and small pelvics; dark olive-black above, MARBLED sides, a pale "
              "mottled belly (the coat pattern `mottle`). Each fin is one membrane sheet. A slow SWIMMER near the bottom (the fish's plumbing).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [1.0, 3.0], "speed": [0.2, 0.6], "hz": 0.9}},
    "colors": {"body": "#56563e", "back": "#2a2a1e", "pale": "#c8c2a8", "fin": "#3a3a2a", "tail": "#34342a", "barbel": "#4a4a36", "barbel2": "#b8b098",
               "gill": "#1e1e16", "dark": "#0c0c08"},
    "coats": [{"name": "wels (dark olive)"}, {"name": "wels (pale, marbled)", "body": "#7a7458", "back": "#3e3a28", "pale": "#d8d0b8"},
              {"name": "wels (leucistic)", "body": "#d8c8a8", "back": "#c0a888", "pale": "#ece4d4", "fin": "#c8b898", "tail": "#c0b090", "barbel": "#d0bca0"}],
    "parts": R.parts,
}
write("catfish", L, d, sh, eyes, cell=0.0035, tris=(5000, 1500), shade={"back": "@back", "belly": "@pale", "k": 0.04, "at": -0.015, "mode": "mix", "tol": 0.3})
