# THE STURGEONS: sturgeon and beluga sturgeon (one family script, a table below). Both: a long body armoured with FIVE
# ROWS OF BONY SCUTES (one down the back, one along each flank, one along each side of the belly), naked skin between;
# a long flattened SNOUT with FOUR BARBELS in a row across its underside, in front of a toothless protrusible mouth
# UNDER the head; a small eye; the dorsal fin far back over the anal; broad low pectorals; a SHARK-LIKE (heterocercal)
# tail -- the body's end running up into its long upper lobe, the lower lobe short.
#   STURGEON (Atlantic / European sturgeon, Acipenser sturio), 1.8 m: slender, the snout long, narrow and pointed, the
#     barbels round, the mouth small; olive-brown-grey above, the scutes paler and prominent, sharply keeled.
#   BELUGA STURGEON (hausen, Huso huso), 3.2 m: the biggest fish of the rivers -- massive and thick, the snout SHORTER and
#     broader, a HUGE crescent mouth across the whole underside of the head, the barbels flattened; grey-blue, the
#     scutes small and blunt (an old fish's are worn), a white belly.
# python3 sturgeons.py [sturgeon|beluga-sturgeon ...]
import sys, math
from flib import *

SPEC = {
    "sturgeon": dict(L=1.8, hz=0.9, scute=1.0, mouth=0.018, snout=1.0,
        st=[(0.5, 0.002, -0.004, 0.004), (0.46, 0.01, -0.012, 0.016), (0.4, 0.022, -0.024, 0.028), (0.32, 0.042, -0.04, 0.045),
            (0.22, 0.06, -0.054, 0.058), (0.1, 0.068, -0.062, 0.062), (-0.04, 0.064, -0.058, 0.057), (-0.16, 0.05, -0.045, 0.043),
            (-0.26, 0.034, -0.028, 0.026), (-0.33, 0.026, -0.016, 0.014), (-0.36, 0.026, -0.01, 0.009)],
        colors={"body": "#7a7864", "back": "#4e4c3c", "pale": "#e2ded0", "scute": "#d2cdb6", "fin": "#5e5c4a", "tail": "#56543e", "lip": "#d8c8b0",
                "barbel": "#d8ccb4", "gill": "#3a3828", "dark": "#0e0c08"},
        coats=[{"name": "Atlantic sturgeon"}, {"name": "sterlet (smaller, darker)", "body": "#6a6450", "back": "#3a362a", "scute": "#e0d8c0"},
               {"name": "Russian sturgeon", "body": "#6e7466", "back": "#3e443a", "scute": "#c8c8b4"}],
        about="a sturgeon (Atlantic / European, Acipenser sturio), 1.8 m -- slender, the snout long, narrow, flattened and pointed with FOUR round BARBELS "
              "in a row across its underside, the small toothless mouth UNDER the head behind them; FIVE ROWS OF BONY SCUTES, pale and sharply keeled (one "
              "down the back, one along each flank, one along each side of the belly); a small eye; the dorsal fin far back over the anal, broad low "
              "pectorals, pelvics before the anal; the SHARK-LIKE (heterocercal) tail, the body running up into its long upper lobe; olive-brown-grey "
              "above, a cream belly"),
    "beluga-sturgeon": dict(L=3.2, hz=0.6, scute=0.7, mouth=0.04, snout=0.75,
        st=[(0.5, 0.004, -0.008, 0.008), (0.47, 0.016, -0.02, 0.026), (0.42, 0.034, -0.04, 0.046), (0.34, 0.058, -0.062, 0.066),
            (0.24, 0.078, -0.078, 0.078), (0.1, 0.086, -0.086, 0.082), (-0.04, 0.08, -0.08, 0.075), (-0.16, 0.062, -0.06, 0.056),
            (-0.26, 0.04, -0.034, 0.032), (-0.33, 0.03, -0.018, 0.017), (-0.36, 0.029, -0.012, 0.011)],
        colors={"body": "#7e848c", "back": "#4a5058", "pale": "#eceae6", "scute": "#a4a8ac", "fin": "#5a6068", "tail": "#4e545c", "lip": "#d8ccc4",
                "barbel": "#d4ccc4", "gill": "#383c42", "dark": "#0c0c0e"},
        coats=[{"name": "beluga (grey)"}, {"name": "beluga (dark, old)", "body": "#5e646a", "back": "#363a40", "scute": "#8a8e92"},
               {"name": "kaluga", "body": "#7a7e70", "back": "#4a4e40", "scute": "#a8aa98"}],
        about="a beluga sturgeon (hausen), 3.2 m, the biggest fish of the rivers -- massive and thick, the snout SHORTER and broader than a sturgeon's, a "
              "HUGE crescent mouth across the whole underside of the head behind four flattened BARBELS; FIVE ROWS OF BONY SCUTES, small and blunt; a small "
              "eye; the dorsal fin far back over the anal, broad low pectorals; the SHARK-LIKE (heterocercal) tail with its long upper lobe; grey-blue above, "
              "a white belly"),
}


def build(name):
    sp = SPEC[name]; st = sp["st"]; L = sp["L"]; sc = sp["scute"]
    XM, XS, XT = -0.04, -0.19, -0.32
    bone = bone_by_x(XM, XS, XT)
    top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
    sh = loft(st, 11, bone, "@body", ids="trunk")
    hx = 0.27   # (the head's back: the gill cover)
    sh += [
        S("ell", id="head", c=[0.33, 0.006, 0], r=[0.09, 0.044 if name == "sturgeon" else 0.06, 0.044 if name == "sturgeon" else 0.064], k=0.012, color="@body"),
        S("tube", id="gill", pts=[[hx + 0.02, top(hx) * 0.8, hw(hx) * 0.6, 0.0025], [hx, top(hx) * 0.3, hw(hx) * 0.98, 0.003], [hx - 0.004, bot(hx) * 0.3, hw(hx) * 0.98, 0.003],
                                  [hx + 0.01, bot(hx) * 0.8, hw(hx) * 0.7, 0.0025]], k=0.003, color="@gill", op="sub", mirror=True),
        # the mouth UNDER the head: lips and a crescent slot
        S("ell", id="lips", c=[0.36, bot(0.36) - 0.002, 0], r=[0.014, 0.006, sp["mouth"] * 1.2], k=0.004, kc=0.003, color="@lip"),
        S("ell", id="mouth", c=[0.36, bot(0.36) - 0.006, 0], r=[0.006, 0.006, sp["mouth"]], k=0.002, color="@dark", op="sub"),
    ]
    # the four BARBELS in a row across the snout's underside, before the mouth
    xb = 0.5 - 0.105 * sp["snout"]
    for i, zf in enumerate([0.25, 0.7]):
        z = hw(xb) * zf
        sh.append(S("horn", id=f"barbel{i}", pts=[[xb, bot(xb) + 0.002, z, 0.003], [xb - 0.004, bot(xb) - 0.012, z, 0.0024], [xb - 0.01, bot(xb) - 0.022, z * 1.05, 0]],
                    color="@barbel", mirror=True, aspect=0.5 if name != "sturgeon" else None, up=[1, 0, 0] if name != "sturgeon" else None))
    # the FIVE ROWS OF SCUTES: keeled plates, each a short bump standing off the skin (k small, so each stays its own)
    def scute(id, c, r, mirror):
        return S("ell", id=id, c=c, r=r, k=0.0015, color="@scute", mirror=True if mirror else None)
    for i, x in enumerate([0.24 - j * 0.042 for j in range(10)]):      # (the back's row, in front of the dorsal fin)
        sh.append(scute(f"scD{i}", [x, top(x) + 0.001, 0], [0.016 * sc, 0.008 * sc, 0.006 * sc], False))
    for i, x in enumerate([0.25 - j * 0.04 for j in range(14)]):       # (the flank's rows)
        y = (top(x) + bot(x)) / 2 + 0.006
        sh.append(scute(f"scL{i}", [x, y, hw(x) + 0.001], [0.014 * sc, 0.006 * sc, 0.006 * sc], True))
    for i, x in enumerate([0.2 - j * 0.045 for j in range(8)]):        # (the belly's rows, between the pectorals and pelvics)
        sh.append(scute(f"scV{i}", [x, bot(x) * 0.8, hw(x) * 0.62], [0.013 * sc, 0.0055 * sc, 0.006 * sc], True))
    # the TAIL: the body's end running up into the long upper lobe (a tapering tube on the tail's bone), a sheet under it
    sh += [S("tube", id="tailAxis", bone="tail", pts=[[-0.33, 0.012, 0, 0.016], [-0.38, 0.03, 0, 0.011], [-0.44, 0.065, 0, 0.007], [-0.495, 0.11, 0, 0.003]], k=0.006, color="@tail")]
    sh += F([[-0.33, 0.026, 0], [-0.4, 0.05, 0], [-0.47, 0.094, 0], [-0.5, 0.118, 0], [-0.49, 0.09, 0], [-0.45, 0.04, 0], [-0.42, 0.0, 0], [-0.415, -0.03, 0],
             [-0.43, -0.072, 0], [-0.405, -0.075, 0], [-0.37, -0.04, 0], [-0.33, -0.014, 0]], "@tail", "caudal", bone="tail")
    # fins: the dorsal far back over the anal, the pelvics before the anal, broad low pectorals held out flat
    sh += F([[-0.19, top(-0.19) - 0.004, 0], [-0.2, top(-0.2) + 0.06, 0], [-0.23, top(-0.23) + 0.065, 0], [-0.28, top(-0.28) + 0.03, 0], [-0.3, top(-0.3) - 0.003, 0]], "@fin", "dorsal", bone=bone)
    sh += F([[-0.21, bot(-0.21) + 0.004, 0], [-0.22, bot(-0.22) - 0.05, 0], [-0.25, bot(-0.25) - 0.052, 0], [-0.29, bot(-0.29) - 0.02, 0], [-0.3, bot(-0.3) + 0.003, 0]], "@fin", "anal", bone=bone)
    sh += F([[-0.12, bot(-0.12) + 0.004, hw(-0.12) * 0.55], [-0.14, bot(-0.14) + 0.002, hw(-0.14) * 0.6], [-0.2, bot(-0.2) - 0.02, hw(-0.2) * 1.4], [-0.17, bot(-0.17) - 0.022, hw(-0.17) * 1.3]], "@fin", "pelvic", mirror=True)
    sh += F([[0.25, bot(0.25) * 0.55, hw(0.25) * 0.9], [0.22, bot(0.22) * 0.6, hw(0.22) * 0.95], [0.12, bot(0.12) - 0.01, hw(0.12) + 0.06], [0.15, bot(0.15) - 0.006, hw(0.15) + 0.07],
             [0.21, bot(0.21) * 0.7, hw(0.21) + 0.035]], "@fin", "pectoral", mirror=True)
    ex = 0.335 if name == "sturgeon" else 0.35
    eyes = {"at": [ex, top(ex) * 0.6, hw(ex) * 0.82], "from": [ex - 0.01, top(ex) * 0.5, 0], "r": 0.0075 * (1 if name == "sturgeon" else 0.8), "color": "#0a0a08",
            "iris": "#a89a6a", "pupil": "round", "lid": "@body", "sink": 0.35, "bone": "body"}
    R = swimmer_rig(L, XM, XS, XT, sp["hz"], 0.07, degs=(2, 6, 12))
    d = {
        "name": name,
        "_about": f"SCULPTED (2026-11-21, code/tools/creaturegen/rework/fish/sturgeons.py): {sp['about']}. Each fin is one membrane sheet. A slow SWIMMER near the bottom (the fish's plumbing).",
        "kind": "parts",
        "facet": False,
        "flags": {"fly": {"alt": [0.8, 2.5], "speed": [0.2, 0.7], "hz": sp["hz"]}},
        "colors": sp["colors"],
        "coats": sp["coats"],
        "parts": R.parts,
    }
    write(name, L, d, sh, eyes, cell=0.0035, tris=(5200, 1600), shade={"back": "@back", "belly": "@pale", "k": 0.03, "at": -0.032, "mode": "mix", "tol": 0.3})


for n in (sys.argv[1:] or list(SPEC)): build(n)
