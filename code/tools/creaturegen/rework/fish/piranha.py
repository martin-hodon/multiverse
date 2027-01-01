# RED-BELLIED PIRANHA (Pygocentrus nattereri), 30 cm. What makes it a piranha: DEEP-BODIED, nearly a disc (its depth
# over half its standard length), a blunt rounded head with a steep forehead, a heavy JUTTING lower jaw lined with
# TRIANGULAR TEETH, the throat, belly and anal fin RED; silver-grey above glittering with dark specks, a black-edged
# tail, a long anal fin, the little adipose fin, a saw-edged keel along the belly.
from flib import *

L = 0.3
XM, XS, XT = -0.05, -0.2, -0.31
bone = bone_by_x(XM, XS, XT)
st = [(0.47, -0.025, -0.052, 0.022), (0.45, 0.02, -0.09, 0.036), (0.44, 0.085, -0.11, 0.044), (0.38, 0.13, -0.14, 0.058),
      (0.3, 0.17, -0.165, 0.068), (0.2, 0.19, -0.18, 0.072), (0.08, 0.18, -0.17, 0.068), (-0.04, 0.14, -0.13, 0.056),
      (-0.16, 0.085, -0.08, 0.036), (-0.26, 0.045, -0.042, 0.02), (-0.32, 0.036, -0.034, 0.014)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.2}       # (fine scales)
sh = loft(st, 11, bone, "@body", ids="trunk", pat="rowscales", frame=FR, pat_x=0.36)
sh += [
    S("ell", id="cheek", c=[0.4, -0.03, 0], r=[0.08, 0.09, 0.056], k=0.014, color="@body"),
    # the RED throat and belly, painted from the chin back to the anal fin
    S("ell", id="red", c=[0.18, -0.15, 0], r=[0.34, 0.075, 0.2], k=0.001, kc=0.03, color="@red", op="paint"),
    # the BLUNT deep snout and the heavy UNDERSLUNG LOWER JAW jutting forward past it, its chin deep and square
    S("ell", id="jaw", c=[0.5, -0.072, 0], r=[0.06, 0.03, 0.04], k=0.008, kc=0.005, color="@jaw"),
    S("ell", id="chin", c=[0.54, -0.07, 0], r=[0.022, 0.026, 0.028], k=0.008, color="@jaw"),
    # the mouth: one clean dark line where the jutting jaw meets the snout, swept back along the side to the corner
    gape(st, [(0.475, -0.05), (0.462, -0.053), (0.44, -0.058), (0.415, -0.064)], 0.0075),
    S("tube", id="gill", pts=[[0.35, 0.12, hw(0.35) * 0.7, 0.004], [0.32, 0.05, hw(0.32) * 0.98, 0.0045], [0.312, -0.03, hw(0.312) * 0.98, 0.0045],
                              [0.32, -0.1, hw(0.32) * 0.85, 0.004], [0.345, -0.14, hw(0.345) * 0.6, 0.0035]], k=0.003, color="@gill", op="sub", mirror=True),
]
# the TEETH: clean white triangles standing up from the jutting lower jaw's rim, in front of the upper lip
for i, (x, z) in enumerate([(0.55, 0.006), (0.542, 0.014), (0.53, 0.02)]):
    sh.append(S("horn", id=f"toothL{i}", pts=[[x, -0.054, z, 0.0055], [x + 0.0005, -0.045, z, 0.004], [x + 0.001, -0.03, z, 0]], color="@tooth", mirror=True))
# fins: the dorsal mid-back, the little adipose, the LONG anal (red), small pelvics, the pectorals, a broad tail
# edged black (a dark band over its base and the margin)
sh += F([[0.12, top(0.12) - 0.005, 0], [0.09, top(0.09) + 0.1, 0], [0.04, top(0.04) + 0.11, 0], [-0.03, top(-0.03) + 0.06, 0], [-0.06, top(-0.06) - 0.004, 0]], "@fin", "dorsal", bone=bone)
xa = -0.18
sh += [S("ell", id="adipose", bone="mid", c=[xa, top(xa) + 0.008, 0], r=[0.022, 0.014, 0.004], rot=[0, 0, -12], k=0.003, color="@fin")]
sh += F([[0.0, bot(0.0) + 0.006, 0], [-0.02, bot(-0.02) - 0.06, 0], [-0.1, bot(-0.1) - 0.07, 0], [-0.2, bot(-0.2) - 0.05, 0], [-0.25, bot(-0.25) - 0.02, 0], [-0.25, bot(-0.25) + 0.004, 0]], "@redfin", "anal", bone=bone)
sh += F([[0.12, bot(0.12) + 0.006, hw(0.12) * 0.4], [0.1, bot(0.1) + 0.004, hw(0.1) * 0.45], [0.04, bot(0.04) - 0.04, hw(0.04) * 0.6], [0.07, bot(0.07) - 0.045, hw(0.07) * 0.55]], "@redfin", "pelvic", mirror=True)
sh += F([[0.34, -0.06, hw(0.34) * 0.95], [0.335, -0.085, hw(0.335) * 0.95], [0.25, -0.11, hw(0.25) * 1.3], [0.24, -0.09, hw(0.24) * 1.35], [0.28, -0.065, hw(0.28) * 1.2]], "@redfin", "pectoral", mirror=True)
caud = [[-0.305, 0.034, 0], [-0.37, 0.1, 0], [-0.46, 0.15, 0], [-0.5, 0.14, 0], [-0.47, 0.05, 0], [-0.45, 0.0, 0], [-0.47, -0.05, 0], [-0.5, -0.14, 0], [-0.46, -0.15, 0], [-0.37, -0.1, 0], [-0.305, -0.034, 0]]
sh += F(caud, "@tail", "caudal", bone="tail")
eyes = {"at": [0.43, 0.04, hw(0.43) * 0.9], "from": [0.415, 0.035, 0], "r": 0.024, "color": "#0a0604", "iris": "#c84a2a", "pupil": "round", "lid": "@body", "sink": 0.35, "bone": "body"}

R = swimmer_rig(L, XM, XS, XT, 2.4, 0.15)
d = {
    "name": "piranha",
    "_about": "SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/piranha.py): a red-bellied piranha, 30 cm -- DEEP-BODIED, nearly a disc (its depth over "
              "half its standard length), a blunt rounded head with a steep forehead, the heavy JUTTING lower jaw and both jaws lined with TRIANGULAR TEETH "
              "(`horn`s) in the parted lips; the throat, belly, lower jaw, pectorals, pelvics and the long anal fin RED, the rest silver-grey glittering over "
              "fine scales; the dorsal mid-back, the little ADIPOSE fin, a broad dark tail; a red eye. Each fin is one membrane sheet. A "
              "SWIMMER (the fish's plumbing).",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.3, 1.2], "speed": [0.3, 1.0], "hz": 2.4}},
    "colors": {"body": "#7e858e", "back": "#323840", "jaw": "#a8aaae", "pale": "#b8bcc0", "red": "#c8402a", "redfin": "#b84a30", "fin": "#5e646c", "tail": "#3e4248",
               "gill": "#3a3e44", "tooth": "#f4f0e4", "dark": "#0c0c0e"},
    "coats": [{"name": "red-bellied piranha"}, {"name": "piranha (golden, spawning)", "body": "#a89a6a", "back": "#5a5030", "red": "#d8582a", "jaw": "#b8a878"},
              {"name": "piranha (dark adult)", "body": "#6a6e74", "back": "#3a3e44", "red": "#a8301e", "redfin": "#8a3020"}],
    "parts": R.parts,
}
write("piranha", L, d, sh, eyes, cell=0.0045, shade={"back": "@back", "belly": "@pale", "k": 0.05, "at": 0.03, "mode": "mix", "tol": 0.3})
