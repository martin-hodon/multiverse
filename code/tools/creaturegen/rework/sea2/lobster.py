# EUROPEAN LOBSTER (Homarus gammarus), 45 cm from the rostrum to the tail fan -- and, as a coat, the AMERICAN LOBSTER
# (Homarus americanus). What makes it a lobster: a LONG body -- the cylindrical CARAPACE with its pointed ROSTRUM and the
# cervical groove across it, then the long SEGMENTED ABDOMEN (six rings, each with its side flap, the pleuron) ending in
# a broad TAIL FAN (the telson between two pairs of uropods); two BIG ASYMMETRICAL CLAWS held forward -- the heavy
# CRUSHER with blunt molar knobs, the slender CUTTER with fine teeth; two very LONG ANTENNAE swept back past the body,
# two pairs of short forked antennules; dark eyes on short stalks; FOUR PAIRS of thin walking legs. LIVE colours: the
# European dark blue-black above, flecked, cream-yellow beneath; the American olive-brown with orange-tipped claws and
# spines and red antennae; the rare bright-blue one.
# Authored at unit length (x forward, y up, the ground at y = 0), scaled by L.
import math
from sl import *

L = 0.45
Y = 0.13                                                     # (the body's axis above the ground)
st = [(0.43, Y + 0.025, Y - 0.025, 0.026), (0.39, Y + 0.045, Y - 0.045, 0.05), (0.32, Y + 0.068, Y - 0.06, 0.066), (0.22, Y + 0.076, Y - 0.066, 0.074),
      (0.12, Y + 0.074, Y - 0.066, 0.074), (0.05, Y + 0.068, Y - 0.06, 0.07)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
FR = {"o": [0, Y, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.12}
sh = loft(st, 7, lambda x: "body", "@body", ids="cara", pat="mottle", frame=FR, kf=0.4)
sh += [
    # the CERVICAL GROOVE across the carapace, the branchial ridge's line along each side
    S("tube", id="cervical", pts=[[0.26, Y + 0.077, 0, 0.0055], [0.25, Y + 0.06, 0.045, 0.0055], [0.27, Y + 0.02, 0.07, 0.005], [0.3, Y - 0.02, 0.066, 0.004]], k=0.003, color="@dark", op="sub", mirror=True),
    S("tube", id="branchial", pts=[[0.24, Y + 0.0, 0.074, 0.004], [0.12, Y - 0.005, 0.076, 0.004], [0.06, Y - 0.01, 0.07, 0.0035]], k=0.003, color="@dark", op="sub", mirror=True),
    S("ell", id="under", c=[0.2, Y - 0.07, 0], r=[0.24, 0.02, 0.07], k=0.001, kc=0.02, color="@under", op="paint"),
    # the EYES on short stalks either side of the rostrum's root
    S("tube", id="stalk", pts=[[0.41, Y + 0.02, 0.012, 0.009], [0.435, Y + 0.03, 0.026, 0.008]], k=0.004, color="@body", mirror=True),
    S("ell", id="eye", c=[0.442, Y + 0.033, 0.03], r=[0.012, 0.011, 0.011], k=0.002, color="@eye", mirror=True),
    S("ell", id="mouthparts", c=[0.42, Y - 0.04, 0], r=[0.03, 0.025, 0.025], k=0.008, color="@under"),
]
# the ROSTRUM: a toothed spike forward between the eyes
sh.append(S("horn", id="rostrum", pts=[[0.38, Y + 0.05, 0, 0.012], [0.44, Y + 0.035, 0, 0.008], [0.5, Y + 0.032, 0, 0.003], [0.52, Y + 0.034, 0, 0]], color="@body"))
for i, x in enumerate((0.42, 0.46)):
    sh.append(S("horn", id=f"rtooth{i}", pts=[[x, Y + 0.036, 0.004, 0.003], [x + 0.008, Y + 0.04, 0.009, 0.0015], [x + 0.015, Y + 0.042, 0.012, 0]], color="@tip", mirror=True))
# the ABDOMEN: six rings, each its own ellipsoid (a tight blend, so the joints show), its PLEURON hanging either side;
# on three bones that curl the tail a little
ABD = [(0.0, 0.052, 0.066, 0.05), (-0.08, 0.05, 0.064, 0.048), (-0.16, 0.048, 0.06, 0.046), (-0.24, 0.045, 0.055, 0.043), (-0.31, 0.041, 0.048, 0.039), (-0.375, 0.035, 0.04, 0.035)]
abone = lambda x: "body" if x > -0.04 else "abd1" if x > -0.2 else "abd2" if x > -0.34 else "abd3"
for i, (x, ry, rz, rx) in enumerate(ABD):
    yc = Y + 0.012 - 0.004 * i
    sh.append(S("ell", id=f"seg{i}", bone=abone(x), c=[x, yc, 0], r=[rx, ry, rz], k=0.006, color="@body", pat="mottle", frame=FR))
    sh.append(S("ell", id=f"tergum{i}", bone=abone(x), c=[x - rx * 0.35, yc + ry * 0.55, 0], r=[rx * 0.45, ry * 0.42, rz * 0.82], k=0.006, color="@body"))
    sh.append(S("ell", id=f"pleuron{i}", bone=abone(x), c=[x - 0.004, yc - ry * 0.55, rz * 0.82], r=[rx * 0.8, ry * 0.65, 0.014], rot=[-12, 0, 0], k=0.005, color="@body", mirror=True))
    sh.append(S("ell", id=f"segline{i}", bone=abone(x), c=[x - rx * 0.92, yc, 0], r=[0.006, ry * 1.2, rz * 1.2], k=0.001, kc=0.002, color="@dark", op="paint"))
    sh.append(S("ell", id=f"swim{i}", bone=abone(x), c=[x, yc - ry - 0.008, 0.02], r=[0.018, 0.012, 0.006], rot=[0, 0, 20], k=0.003, color="@under", mirror=True))
sh.append(S("ell", id="abdunder", bone="abd1", c=[-0.18, Y - 0.04, 0], r=[0.22, 0.016, 0.05], k=0.001, kc=0.015, color="@under", op="paint"))
# the TAIL FAN: the telson in the middle and two pairs of uropods, broad plates spread flat, their hind edges fringed
yt = Y - 0.012
sh += F([[-0.39, yt + 0.004, 0.022], [-0.49, yt - 0.004, 0.032], [-0.515, yt - 0.006, 0.0], [-0.49, yt - 0.004, -0.032], [-0.39, yt + 0.004, -0.022]], "@fan", "telson", bone="fan", r=0.0045, rays=False)
sh += F([[-0.385, yt + 0.004, 0.026], [-0.45, yt - 0.002, 0.075], [-0.505, yt - 0.006, 0.09], [-0.52, yt - 0.007, 0.06], [-0.495, yt - 0.006, 0.036], [-0.4, yt + 0.002, 0.016]], "@fan", "exopod", bone="fan", mirror=True, r=0.0045)
sh += F([[-0.39, yt + 0.006, 0.02], [-0.47, yt + 0.0, 0.052], [-0.51, yt - 0.002, 0.035], [-0.49, yt, 0.02], [-0.4, yt + 0.004, 0.01]], "@fan", "endopod", bone="fan", mirror=True, r=0.0045)
sh.append(S("ell", id="fanedge", bone="fan", c=[-0.51, yt, 0], r=[0.02, 0.03, 0.1], k=0.001, kc=0.01, color="@fanedge", op="paint"))
# the LONG ANTENNAE: from under the eyes, out and swept back along the sides, longer than the body; the antennal
# scale at each root; two pairs of short forked ANTENNULES in front
for nm, s in (("L", 1), ("R", -1)):
    pts = [[0.44, Y - 0.005, s * 0.03, 0.008], [0.5, Y + 0.0, s * 0.055, 0.0065], [0.55, Y + 0.015, s * 0.11, 0.0055], [0.54, Y + 0.03, s * 0.19, 0.0048],
           [0.48, Y + 0.04, s * 0.27, 0.0045], [0.32, Y + 0.04, s * 0.33, 0.0035], [0.12, Y + 0.035, s * 0.36, 0.0028], [-0.1, Y + 0.03, s * 0.37, 0.002], [-0.3, Y + 0.025, s * 0.36, 0]]
    sh.append(S("horn", id=f"antenna{nm}", bone=f"ant{nm}", pts=pts, color="@antenna"))
    sh.append(S("horn", id=f"scale{nm}", pts=[[0.44, Y + 0.0, s * 0.035, 0.006], [0.47, Y + 0.004, s * 0.045, 0.004], [0.5, Y + 0.008, s * 0.05, 0]], color="@body"))
    for j, (dz, dy) in enumerate(((0.012, 0.01), (0.022, -0.006))):
        sh.append(S("horn", id=f"antennule{nm}{j}", pts=[[0.44, Y + 0.005, s * 0.012, 0.0045], [0.49, Y + 0.012, s * (0.016 + dz * 0.2), 0.0035], [0.56, Y + 0.02 + dy, s * (0.02 + dz), 0]], color="@antenna"))

# the CLAWS: held forward on a short merus and carpus, BROAD seen from above and flattened top to bottom, their two
# fingers side by side so the bite opens sideways. The CRUSHER (its left here) heavy, its fingers short, thick and blunt
# with molar knobs; the CUTTER (its right) longer and slender, its fingers long and fine-toothed, crossing at the tips.
# Built one side each (not mirrored): the dactyl -- the inner, movable finger -- on its own bone, pinching now and then.
def claw(s, nm, crusher):
    d = norm([1.0, 0.0, s * 0.22])                     # (the claw's heading: forward, a little out)
    n = [-d[2], 0, d[0]] if s > 0 else [d[2], 0, -d[0]]  # (outward, level)
    q = lambda a, t, out=0.0, up=0.0: [a[0] + d[0] * t + n[0] * out, a[1] + up, a[2] + d[2] * t + n[2] * out]
    hip = [0.36, Y - 0.045, s * 0.05]
    knee = [0.415, Y - 0.04, s * 0.125]
    wrist = [0.48, Y - 0.032, s * 0.155]
    out = [S("tube", id=f"merus{nm}", bone=f"che{nm}", pts=[hip + [0.016], mul(add(hip, knee), 0.5) + [0.02], knee + [0.018]], k=0.006, color="@body"),
           S("ell", id=f"carpus{nm}", bone=f"che{nm}", c=mul(add(knee, wrist), 0.5), r=[0.04, 0.022, 0.026], rot=rot_to(sub(wrist, knee)), k=0.008, color="@body", pat="mottle", frame=FR)]
    out.append(S("horn", id=f"cspine{nm}", bone=f"che{nm}", pts=[q(knee, 0.03, 0, 0.016) + [0.006], q(knee, 0.04, 0.004, 0.028) + [0.003], q(knee, 0.048, 0.006, 0.034) + [0]], color="@tip"))
    PL, ry, rz = (0.16, 0.042, 0.066) if crusher else (0.17, 0.032, 0.048)
    pc = q(wrist, PL * 0.5)
    out += [S("ell", id=f"palm{nm}", bone=f"che{nm}", c=pc, r=[PL * 0.56, ry, rz], rot=rot_to(d), k=0.008, color="@body", pat="mottle", frame=FR),
            S("ell", id=f"palmunder{nm}", bone=f"che{nm}", c=add(pc, [0, -ry * 0.8, 0]), r=[PL * 0.5, ry * 0.45, rz * 0.9], rot=rot_to(d), k=0.001, kc=0.01, color="@under", op="paint")]
    base = q(wrist, PL * 0.95)
    if crusher:   # (short, thick, blunt fingers; low round molar knobs along the bite)
        FL, fr = 0.1, 0.028
    else:         # (long, slender fingers)
        FL, fr = 0.15, 0.019
    w = rz * 0.48
    fix = [q(base, 0, w) + [fr], q(base, FL * 0.45, w * 0.8) + [fr * 0.78], q(base, FL * 0.85, w * 0.25) + [fr * 0.48], q(base, FL, -w * 0.05) + [fr * 0.3]]
    dac = [q(base, 0, -w) + [fr * 0.95], q(base, FL * 0.45, -w * 0.8) + [fr * 0.75], q(base, FL * 0.85, -w * 0.25) + [fr * 0.46], q(base, FL, w * 0.05) + [fr * 0.3]]
    out += [S("tube", id=f"fixed{nm}", bone=f"che{nm}", pts=fix[:3], k=0.006, color="@body"),
            S("horn", id=f"fixedtip{nm}", bone=f"che{nm}", pts=[fix[2], fix[3], q(base, FL + 0.016, -w * 0.12) + [0]], color="@tip"),
            S("tube", id=f"dactyl{nm}", bone=f"dac{nm}", pts=dac[:3], k=0.006, color="@body"),
            S("horn", id=f"dactyltip{nm}", bone=f"dac{nm}", pts=[dac[2], dac[3], q(base, FL + 0.014, w * 0.12) + [0]], color="@tip")]
    # (the teeth along the bite: few big molar knobs on the crusher, many small on the cutter)
    nt = 3 if crusher else 7
    for j in range(nt):
        t = (0.15 + 0.6 * j / (nt - 1)) * FL
        kr = 0.009 if crusher else 0.004
        for sd, bn in ((1, f"che{nm}"), (-1, f"dac{nm}")):
            ww = w * (0.8 - 0.55 * t / FL) - fr * (0.78 - 0.3 * t / FL) * 0.75
            out.append(S("ell", id=f"ctooth{nm}{j}{'fd'[sd < 0]}", bone=bn, c=q(base, t, sd * ww), r=[kr, kr * 0.8, kr], k=kr * 0.5, color="@tooth"))
    # (the knobbly tubercles over the palm's top)
    for j in range(6):
        out.append(S("ell", id=f"tuber{nm}{j}", bone=f"che{nm}", c=q(wrist, 0.025 + 0.022 * j, rz * (0.35 if j % 2 else -0.15), ry * 0.85), r=[0.007, 0.006, 0.007], k=0.003, color="@body"))
    return out, q(base, 0, -w)
crL, baseL = claw(1, "L", True)
cuR, baseR = claw(-1, "R", False)
sh += crL + cuR
# the FOUR PAIRS OF WALKING LEGS: thin, jointed, the knee up and out, the foot down on the ground; the first two pairs
# ending in tiny pincers
LEGS = [0.3, 0.24, 0.18, 0.12]
for i, x in enumerate(LEGS):
    hip = [x, Y - 0.055, 0.05]
    knee = [x + 0.01 - 0.012 * i, Y - 0.01, 0.14 + 0.005 * i]
    foot = [x + 0.03 - 0.035 * i, 0.0, 0.2 + 0.01 * i]
    ank = lerp(knee, foot, 0.62)
    bn = f"legL{i}"
    sh += [S("tube", id=f"femur{i}", bone=bn, pts=[hip + [0.011], mul(add(hip, knee), 0.5) + [0.0095], knee + [0.008]], k=0.004, color="@leg", mirror=True),
           S("tube", id=f"tibia{i}", bone=bn, pts=[knee + [0.008], ank + [0.0065]], k=0.003, color="@leg", mirror=True),
           S("horn", id=f"dactylus{i}", bone=bn, pts=[ank + [0.0065], lerp(ank, foot, 0.6) + [0.004], foot + [0]], color="@legtip", mirror=True)]

R = Rig()
R.add("body", None, [0, Y, 0], shape=tube_part([0.4, 0, 0], [-0.4, 0, 0], 0.07, 0.04))
R.add("abd1", "body", [-0.04, 0.008, 0], shape=tube_part([0, 0, 0], [-0.16, 0, 0], 0.05, 0.045), anim={"axis": "z", "deg": 2, "speed": 0.3, "phase": 0})
R.add("abd2", "abd1", [-0.16, -0.006, 0], shape=tube_part([0, 0, 0], [-0.14, 0, 0], 0.045, 0.038), anim={"axis": "z", "deg": 3, "speed": 0.3, "phase": -0.5})
R.add("abd3", "abd2", [-0.14, -0.006, 0], shape=tube_part([0, 0, 0], [-0.05, 0, 0], 0.038, 0.03), anim={"axis": "z", "deg": 3, "speed": 0.3, "phase": -1.0})
R.add("fan", "abd3", [-0.04, -0.004, 0], shape=tube_part([0, 0, 0], [-0.1, 0, 0], 0.02, 0.01), anim={"axis": "z", "deg": 4, "speed": 0.3, "phase": -1.5})
for nm, s in (("L", 1), ("R", -1)):
    R.add(f"ant{nm}", "body", [0.44, -0.005, s * 0.03], shape={"shape": "sphere", "size": {"r": 0.01}}, anim={"axis": "y", "deg": 8, "speed": 0.4, "phase": 0 if s > 0 else 1.9})
    R.add(f"che{nm}", "body", [0.36, -0.045, s * 0.05], shape={"shape": "sphere", "size": {"r": 0.02}}, anim={"axis": "y", "deg": 3, "speed": 0.25, "phase": 0 if s > 0 else 2.1})
    base = baseL if s > 0 else baseR
    R.add(f"dac{nm}", f"che{nm}", [base[0] - 0.36, base[1] - Y + 0.045, base[2] - s * 0.05], shape={"shape": "sphere", "size": {"r": 0.01}},
          anim={"axis": "y", "deg": 8, "speed": 0.4, "phase": 0 if s > 0 else 2.5, "flick": 3})
    for i, x in enumerate(LEGS):
        ph = (0 if (i % 2 == 0) == (s > 0) else math.pi)
        R.add(f"leg{nm}{i}", "body", [x, -0.055, s * 0.05], shape={"shape": "sphere", "size": {"r": 0.01}}, anim={"axis": "y", "deg": 10, "speed": 0.9, "phase": ph})
d = {
    "name": "lobster",
    "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/sea2/lobster.py; bases: the crab's legs and claws, the fish's loft): a European lobster "
              "(Homarus gammarus), 45 cm from the rostrum to the tail fan -- a LONG body: the cylindrical CARAPACE with its toothed ROSTRUM, the "
              "cervical groove and branchial lines cut across it; the long SEGMENTED ABDOMEN, six rings each with its raised tergum, a dark joint line and "
              "its side flap (pleuron), swimmerets under them, ending in a broad TAIL FAN (the telson between two pairs of uropods, flat membranes); two "
              "BIG ASYMMETRICAL CLAWS held forward on merus and carpus -- the heavy CRUSHER (its left) with short blunt fingers and molar knobs, the slender "
              "CUTTER (its right) with long fine-toothed fingers, each dactyl on its own bone pinching now and then (`flick`); two very LONG ANTENNAE "
              "(`horn`s) swept back past the body, two pairs of short ANTENNULES, the antennal scales; dark eyes on short stalks; FOUR PAIRS of thin "
              "jointed walking legs. Live colours: dark blue-black flecked (`mottle`) above, cream-yellow beneath. The AMERICAN LOBSTER is a coat "
              "(olive-brown, orange-tipped claws and spines, red antennae), and the rare bright-blue one. A walker on the floor (`print: none`), the "
              "abdomen and fan curling a little.",
    "kind": "parts",
    "facet": False,
    "flags": {"print": "none", "legLen": 0.13 * L},
    "colors": {"body": "#1e2a44", "back": "#141c30", "under": "#d8c890", "leg": "#3a4a6a", "legtip": "#4a5a7a", "tip": "#9a8a68", "tooth": "#a89c80",
               "antenna": "#8a5a3a", "fan": "#24304c", "fanedge": "#6a5a7a", "eye": "#0a0806", "dark": "#0a0c14"},
    "coats": [{"name": "European lobster"},
              {"name": "American lobster", "body": "#4a3e26", "back": "#2e2616", "leg": "#6a4a2a", "legtip": "#c86a2a", "tip": "#d8762e", "tooth": "#e0a060",
               "antenna": "#b8402a", "fan": "#4e3e26", "fanedge": "#a8602a", "under": "#d8b878"},
              {"name": "lobster (rare blue)", "body": "#2a62b8", "back": "#1e4a90", "leg": "#3a78c8", "fan": "#2e66b8", "fanedge": "#5a8ad0", "tip": "#9ac0e8", "antenna": "#3a5a90"}],
    "parts": scale_rig(R.parts, L),
}
write("lobster", L, d, sh, None, cell=0.004, tris=(7000, 2200), shade={"back": 0.75, "belly": 1.0, "k": 0.03, "at": 0.0, "on": "@body", "mode": "mix", "tol": 0.03})
