# THE RIVER SALMONIDS: huchen and grayling (one family script, a table below). Both carry the salmonid's little
# ADIPOSE fin between the dorsal and the tail. What tells them apart:
#   HUCHEN (Danube salmon, Hucho hucho), 1.0 m: LONG and nearly ROUND in section (a torpedo), a broad flat-topped head
#     and a big mouth reaching back behind the small eye; a small dorsal mid-back; copper-red flanks under a grey-green
#     back, sprinkled with small dark X- and crescent-shaped spots above.
#   GRAYLING (Thymallus thymallus), 40 cm: slim, a SMALL pointed head with a little UNDERSLUNG mouth, the huge SAIL of a
#     dorsal fin (a long base, rising to its tallest at the rear; purple and red-edged, spotted), silver-grey with a
#     violet sheen, dark lengthwise lines along the scale rows and a few black spots on the fore flank.
# python3 salmonids.py [huchen|grayling ...]
import sys
from flib import *

SPEC = {
    "huchen": dict(L=1.0, hz=1.4, ex=0.405, er=0.013,
        st=[(0.5, 0.004, -0.016, 0.01), (0.47, 0.02, -0.032, 0.024), (0.42, 0.038, -0.048, 0.038), (0.34, 0.056, -0.06, 0.05),
            (0.24, 0.066, -0.066, 0.056), (0.1, 0.07, -0.07, 0.058), (-0.04, 0.066, -0.066, 0.054), (-0.15, 0.054, -0.054, 0.043),
            (-0.24, 0.038, -0.038, 0.028), (-0.31, 0.028, -0.028, 0.017), (-0.335, 0.027, -0.027, 0.015)],
        colors={"body": "#8a7a62", "flank": "#b8683e", "back": "#4e5446", "pale": "#ead8c4", "fin": "#7a5a48", "tail": "#6a5040", "adipose": "#8a6048",
                "gill": "#4a3a2e", "dark": "#100c08", "lip": "#c8a088"},
        coats=[{"name": "huchen (spawning, copper-red)"}, {"name": "huchen (silver, autumn)", "body": "#a8a49a", "flank": "#a89a8a", "back": "#4a5048", "fin": "#6a6a60", "tail": "#5a5a52"},
               {"name": "taimen", "body": "#8a6a50", "flank": "#a84a2a", "back": "#4a4a3a", "fin": "#8a4a30", "tail": "#7a4028"}]),
    "grayling": dict(L=0.4, hz=2.2, ex=0.42, er=0.022,
        st=[(0.5, -0.002, -0.014, 0.006), (0.47, 0.012, -0.03, 0.016), (0.42, 0.034, -0.05, 0.028), (0.34, 0.062, -0.07, 0.04),
            (0.24, 0.08, -0.082, 0.046), (0.12, 0.086, -0.086, 0.047), (0.0, 0.08, -0.08, 0.043), (-0.12, 0.062, -0.062, 0.034),
            (-0.22, 0.04, -0.04, 0.022), (-0.3, 0.027, -0.027, 0.014), (-0.335, 0.025, -0.025, 0.012)],
        colors={"body": "#9a9ca8", "back": "#4a4e5c", "pale": "#e8e6ea", "fin": "#6a4a64", "tail": "#625a66", "adipose": "#6a6070", "edge": "#b84a3a",
                "gill": "#40404a", "dark": "#0c0c10", "lip": "#c8c4cc", "line": "#545868"},
        coats=[{"name": "grayling"}, {"name": "grayling (golden, spawning)", "body": "#a89a78", "back": "#4e4a38", "fin": "#7a3a5a"},
               {"name": "Arctic grayling", "body": "#8a94a8", "back": "#3a4458", "fin": "#5a3a8a", "edge": "#d84a8a"}]),
}


def build(name):
    sp = SPEC[name]; st = sp["st"]; L = sp["L"]
    XM, XS, XT = -0.06, -0.21, -0.315
    bone = bone_by_x(XM, XS, XT)
    top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
    if name == "huchen":
        # (small dark spots over the upper body and head: the trout's spots, its frame set low so none of its red ones show)
        FR = {"o": [0, -0.12, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.09}
        sh = loft(st, 11, bone, "@body", ids="trunk", pat="trout", frame=FR)
        sh += [
            S("ell", id="cheek", c=[0.36, -0.012, 0], r=[0.085, 0.05, 0.05], k=0.01, color="@body", pat="trout", frame=FR),
            S("ell", id="crown", c=[0.42, 0.018, 0], r=[0.08, 0.016, 0.034], k=0.01, color="@back", pat="trout", frame=FR),   # (the broad flat top of the head)
            S("ell", id="jaw", c=[0.43, -0.03, 0], r=[0.07, 0.012, 0.032], k=0.008, kc=0.004, color="@lip"),
            gape(st, [(0.505, -0.01), (0.48, -0.014), (0.44, -0.019), (0.39, -0.024), (0.355, -0.028)], 0.0055, inset=1.0),
            S("tube", id="gill", pts=[[0.32, 0.05, hw(0.32) * 0.8, 0.0035], [0.29, 0.015, hw(0.29) * 0.98, 0.004], [0.284, -0.025, hw(0.284) * 0.98, 0.004],
                                      [0.295, -0.05, hw(0.295) * 0.85, 0.0035], [0.315, -0.062, hw(0.315) * 0.6, 0.003]], k=0.003, color="@gill", op="sub", mirror=True),
        ]
        # (the copper-red flank: a broad band painted over the coat, which the countershading leaves alone)
        sh += [S("ell", id="flank", c=[-0.02, -0.004, 0], r=[0.4, 0.034, 0.2], k=0.001, kc=0.022, color="@flank", op="paint")]
        sh += F([[0.08, top(0.08) - 0.004, 0], [0.06, top(0.06) + 0.075, 0], [0.03, top(0.03) + 0.075, 0], [-0.04, top(-0.04) + 0.03, 0], [-0.06, top(-0.06) - 0.004, 0]], "@fin", "dorsal", bone=bone)
        sh += F([[-0.15, bot(-0.15) + 0.004, 0], [-0.16, bot(-0.16) - 0.06, 0], [-0.19, bot(-0.19) - 0.055, 0], [-0.23, bot(-0.23) - 0.02, 0], [-0.24, bot(-0.24) + 0.003, 0]], "@fin", "anal", bone=bone)
        sh += F([[-0.02, bot(-0.02) + 0.004, hw(-0.02) * 0.4], [-0.04, bot(-0.04) + 0.002, hw(-0.04) * 0.45], [-0.1, bot(-0.1) - 0.045, hw(-0.1) * 0.9], [-0.075, bot(-0.075) - 0.05, hw(-0.075) * 0.8]], "@fin", "pelvic", mirror=True)
        sh += F([[0.28, -0.04, hw(0.28) * 0.95], [0.275, -0.058, hw(0.275) * 0.95], [0.18, -0.08, hw(0.18) * 1.4], [0.18, -0.065, hw(0.18) * 1.45], [0.22, -0.045, hw(0.22) * 1.2]], "@fin", "pectoral", mirror=True)
        xa = -0.2
        sh += [S("ell", id="adipose", bone="mid", c=[xa, top(xa) + 0.006, 0], r=[0.022, 0.012, 0.004], rot=[0, 0, -15], k=0.003, color="@adipose")]
        sh += F([[-0.31, 0.022, 0], [-0.38, 0.065, 0], [-0.47, 0.125, 0], [-0.5, 0.12, 0], [-0.47, 0.05, 0], [-0.455, 0.0, 0], [-0.47, -0.05, 0],
                 [-0.5, -0.12, 0], [-0.47, -0.125, 0], [-0.38, -0.065, 0], [-0.31, -0.022, 0]], "@tail", "caudal", bone="tail")
        about = ("a huchen (Danube salmon), 1 m -- LONG and nearly ROUND in section, a torpedo; a broad flat-topped head, the big mouth reaching back behind "
                 "the small eye; a small dorsal mid-back, the salmonid's little ADIPOSE fin before the tail, low pectorals, pelvics under the dorsal, a "
                 "shallow-forked tail; copper-red flanks (its spawning dress) under a grey-green back, sprinkled with small dark spots above and on the head "
                 "(the coat pattern `trout`, only its black spots), a cream belly")
    else:
        FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.3}
        sh = loft(st, 11, bone, "@body", ids="trunk", pat="rowscales", frame=FR, pat_x=0.3)
        sh += [
            S("ell", id="cheek", c=[0.37, -0.012, 0], r=[0.075, 0.055, 0.036], k=0.01, color="@body"),
            S("ell", id="snout", c=[0.46, 0.004, 0], r=[0.045, 0.02, 0.018], k=0.006, color="@back"),
            gape(st, [(0.475, -0.02), (0.46, -0.022), (0.445, -0.026)], 0.0045, inset=0.95),       # (the small underslung mouth)
            S("tube", id="gill", pts=[[0.33, 0.06, hw(0.33) * 0.8, 0.0035], [0.3, 0.02, hw(0.3) * 0.98, 0.004], [0.294, -0.025, hw(0.294) * 0.98, 0.004],
                                      [0.305, -0.06, hw(0.305) * 0.85, 0.0035], [0.325, -0.075, hw(0.325) * 0.6, 0.003]], k=0.003, color="@gill", op="sub", mirror=True),
        ]
        # dark lengthwise lines along the scale rows, and a few black spots on the fore flank
        for i, y in enumerate([0.045, 0.02, -0.005, -0.03]):
            sh.append(S("tube", id=f"row{i}", pts=[[0.27, y * 1.1, hw(0.27) * 0.97, 0.0025], [0.1, y * 1.2, hw(0.1) * 0.99, 0.0028], [-0.1, y * 0.95, hw(-0.1) * 0.99, 0.0025], [-0.28, y * 0.45, hw(-0.28) * 0.97, 0.002]],
                        k=0.001, kc=0.002, color="@line", op="paint", mirror=True))
        for i, (x, y) in enumerate([(0.24, 0.03), (0.2, 0.005), (0.16, 0.04), (0.13, -0.012), (0.09, 0.02)]):
            sh.append(S("ell", id=f"spot{i}", c=[x, y, hw(x)], r=[0.008, 0.007, 0.008], k=0.001, kc=0.002, color="@dark", op="paint", mirror=True))
        # the SAIL: a long-based dorsal from over the pectorals' tips back nearly to the adipose, tallest at its rear;
        # its red margin a second, narrower sheet along the top
        sail = [[0.21, top(0.21) - 0.004, 0], [0.2, top(0.2) + 0.05, 0], [0.12, top(0.12) + 0.09, 0], [0.02, top(0.02) + 0.14, 0], [-0.07, top(-0.07) + 0.17, 0],
                [-0.12, top(-0.12) + 0.15, 0], [-0.135, top(-0.135) + 0.06, 0], [-0.14, top(-0.14) - 0.004, 0]]
        sh += F(sail, "@fin", "dorsal", bone=bone, pat="trout", frame={"o": [0.0, -0.4, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.05})
        sh += F([[0.2, top(0.2) + 0.044, 0.0005], [0.12, top(0.12) + 0.085, 0.0005], [0.02, top(0.02) + 0.135, 0.0005], [-0.07, top(-0.07) + 0.165, 0.0005],
                 [-0.12, top(-0.12) + 0.146, 0.0005], [-0.125, top(-0.125) + 0.16, 0.0005], [-0.07, top(-0.07) + 0.178, 0.0005], [0.02, top(0.02) + 0.148, 0.0005],
                 [0.12, top(0.12) + 0.097, 0.0005], [0.2, top(0.2) + 0.055, 0.0005]], "@edge", "sailEdge", bone=bone, smooth=0, rays=False, r=FIN_R * 1.3)
        sh += F([[-0.13, bot(-0.13) + 0.004, 0], [-0.14, bot(-0.14) - 0.06, 0], [-0.17, bot(-0.17) - 0.055, 0], [-0.22, bot(-0.22) - 0.02, 0], [-0.23, bot(-0.23) + 0.003, 0]], "@fin", "anal", bone=bone)
        sh += F([[0.04, bot(0.04) + 0.004, hw(0.04) * 0.4], [0.02, bot(0.02) + 0.002, hw(0.02) * 0.45], [-0.05, bot(-0.05) - 0.06, hw(-0.05) * 0.9], [-0.025, bot(-0.025) - 0.065, hw(-0.025) * 0.8]], "@fin", "pelvic", mirror=True)
        sh += F([[0.29, -0.045, hw(0.29) * 0.95], [0.285, -0.065, hw(0.285) * 0.95], [0.19, -0.09, hw(0.2) * 1.4], [0.19, -0.072, hw(0.2) * 1.45], [0.23, -0.05, hw(0.23) * 1.2]], "@fin", "pectoral", mirror=True)
        xa = -0.21
        sh += [S("ell", id="adipose", bone="mid", c=[xa, top(xa) + 0.005, 0], r=[0.018, 0.01, 0.0035], rot=[0, 0, -15], k=0.003, color="@adipose")]
        sh += F([[-0.31, 0.02, 0], [-0.38, 0.07, 0], [-0.47, 0.14, 0], [-0.5, 0.135, 0], [-0.455, 0.05, 0], [-0.42, 0.0, 0], [-0.455, -0.05, 0],
                 [-0.5, -0.135, 0], [-0.47, -0.14, 0], [-0.38, -0.07, 0], [-0.31, -0.02, 0]], "@tail", "caudal", bone="tail")
        about = ("a grayling, 40 cm -- slim, a SMALL pointed head with a little UNDERSLUNG mouth; the huge SAIL of a dorsal fin, its base long and its rear "
                 "the tallest, purple with dark spots in rows and a RED margin (a second narrow sheet); the salmonid's ADIPOSE fin, pelvics under the sail, a "
                 "forked tail; silver-grey with a violet sheen over rowed scales (`rowscales`), dark lengthwise lines along the scale rows and a few black "
                 "spots on the fore flank (painted)")
    ex = sp["ex"]
    eyes = {"at": [ex, 0.018, hw(ex) * 0.93], "from": [ex - 0.015, 0.015, 0], "r": sp["er"], "color": "#0a0806", "iris": "#a88a5a" if name == "huchen" else "#b8a060",
            "pupil": "round", "lid": "@body", "sink": 0.35, "bone": "body"}
    R = swimmer_rig(L, XM, XS, XT, sp["hz"], 0.08, degs=(3, 9, 15))
    d = {
        "name": name,
        "_about": f"SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/salmonids.py): {about}. Each fin is one membrane sheet. A SWIMMER (the fish's plumbing).",
        "kind": "parts",
        "facet": False,
        "flags": {"fly": {"alt": [0.4, 1.8], "speed": [0.4, 1.3], "hz": sp["hz"]}},
        "colors": sp["colors"],
        "coats": sp["coats"],
        "parts": R.parts,
    }
    write(name, L, d, sh, eyes, cell=0.00588, shade={"back": "@back", "belly": "@pale", "k": 0.035, "at": -0.01, "mode": "mix", "tol": 0.3})


for n in (sys.argv[1:] or list(SPEC)): build(n)
