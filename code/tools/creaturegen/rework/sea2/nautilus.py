# CHAMBERED NAUTILUS (Nautilus pompilius), the shell 20 cm across. What makes it a nautilus: a smooth, coiled SHELL --
# a logarithmic spiral, each whorl wrapping the one before (involute: only the last shows), the coil's middle a closed
# navel -- cream, banded across with wavy BROWN FLAME STRIPES that fade out over the last part before the opening; the
# animal lives in the last chamber and shows only at the APERTURE, which faces forward under the front of the coil:
# a leathery HOOD (brown, warty, white-flecked) closing the top of the opening against the coil, a big simple EYE on a
# short stalk either side below it, MANY slender TENTACLES (no suckers) spreading forward in a bunch, and the funnel
# (hyponome) underneath that jets it backwards.
# Authored at unit shell diameter (x forward, y up, the coil's centre at the origin), scaled by L.
import math
from sl import *

L = 0.2
W = 3.0                                      # (the whorl expansion: the coil's radius grows threefold a turn)
B = math.log(W) / (2 * math.pi)
PE = math.radians(-95)                       # (the aperture's place: just behind straight below the coil's centre)
A = 0.39
RT, WZ = 0.6, 0.58                           # (a whorl's half height across the coil, half width: shares of its radius)
def rc(p): return A * math.exp(B * (p - PE))
def at(p): return [rc(p) * math.cos(p), rc(p) * math.sin(p), 0]
def tang(p):
    return norm([-math.sin(p) + B * math.cos(p), math.cos(p) + B * math.sin(p), 0])
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.1}
pts = []
N = 44
for i in range(N + 1):
    p = PE - (1.55 * 2 * math.pi) * (1 - i / N) ** 1.0
    q = at(p)
    pts.append(q + [rc(p) * RT, rc(p) * WZ])
sh = chain(pts, "@shell", "whorl", over=1.3, k=0.012)
# (the whorl's UMBILICAL SHOULDER: a broad flank filler inside each station, so the last whorl's sides sweep in over the
# ones before it to the closed navel -- involute, a smooth disc each side, not a ram's horn)
sh += chain([[q[0] * 0.66, q[1] * 0.66, 0, q[3] * 0.75, q[4] * 0.97] for q in pts[N // 3:]], "@shell", "shoulder", over=1.3, k=0.02)
sh += [S("ell", id="core", c=[0, 0, 0], r=[0.1, 0.1, 0.1], k=0.03, color="@shell"),
       S("ell", id="navel", c=[0, 0, 0.0], r=[0.035, 0.035, 0.2], k=0.02, color="@navel", op="sub")]
# the FLAME STRIPES: wavy brown bands right across the whorl (flanks and keel), every ~17 degrees, from the coil's
# front round over the top and back to a quarter turn short of the aperture; each in two halves stepped along, so it
# zig-zags
n = 0
p = PE - math.radians(80)
while p > PE - math.radians(340):
    q, t = at(p), tang(p)
    rr = rc(p)
    nrm = norm(q)                            # (outward, toward the keel)
    for half, (off, dp) in enumerate(((-0.45, 0.0), (0.45, math.radians(4)))):
        c = add(at(p + dp), mul(norm(at(p + dp)), rr * RT * off * 0.9))
        sh.append(S("ell", id=f"flame{n}_{half}", c=c, r=[0.018 + 0.03 * rr, rr * RT * 0.62, rr * WZ * 1.2], rot=rot_to(tang(p + dp)), k=0.001, kc=0.012,
                    color="@stripe", op="paint"))
    n += 1
    p -= math.radians(17)
# the APERTURE hollowed, the animal in it: the body, the HOOD over it, the eyes, the funnel, the TENTACLES
pe, te = at(PE), tang(PE)
re = rc(PE)
sh += [
    S("ell", id="opening", c=add(pe, mul(te, 0.035)), r=[0.06, re * RT * 0.86, re * WZ * 0.82], rot=rot_to(te), k=0.01, color="@inner", op="sub"),
    S("ell", id="head", c=add(pe, [0.03, -0.02, 0]), r=[0.1, re * RT * 0.66, re * WZ * 0.7], k=0.03, color="@flesh"),
    S("ell", id="hood", c=add(pe, [0.08, re * RT * 0.55, 0]), r=[0.15, 0.085, re * WZ * 0.85], rot=[0, 0, -14], k=0.025, color="@hood", pat="mottle", frame=FR),
    S("ell", id="hoodfront", c=add(pe, [0.18, re * RT * 0.4, 0]), r=[0.06, 0.055, re * WZ * 0.65], k=0.025, color="@hood", pat="mottle", frame=FR),
    S("ell", id="eyestalk", c=add(pe, [0.1, 0.02, re * WZ * 0.6]), r=[0.04, 0.035, 0.04], k=0.02, color="@flesh", mirror=True),
    S("tube", id="funnel", pts=[add(pe, [0.04, -0.12, 0]) + [0.035], add(pe, [0.12, -0.15, 0]) + [0.026], add(pe, [0.17, -0.16, 0]) + [0.022]], k=0.015, color="@flesh"),
    S("ell", id="funnelmouth", c=add(pe, [0.19, -0.16, 0]), r=[0.012, 0.014, 0.014], k=0.004, color="@dark", op="sub"),
]
# the TENTACLES: many slender ones in a bunch from the head's front, spreading forward and curling a little
n = 0
for ring, (rad, ln, cnt) in enumerate(((0.05, 0.3, 8), (0.09, 0.26, 9), (0.12, 0.2, 10))):
    for j in range(cnt):
        a = math.radians(-90 + 180 * (j + 0.5 * (ring % 2)) / max(1, cnt - 1)) if cnt > 1 else 0
        if a > math.radians(90.5): continue
        dy, dz = rad * math.sin(a) * 0.8, rad * math.cos(a)
        if dz < -1e-6: continue
        root = add(pe, [0.11, -0.03 + dy, dz * 0.8])
        spread = norm([1.0, dy * 2.2 - 0.12, dz * 2.6])
        curl = [0, -0.05 - 0.03 * ring, 0.02]
        p1 = add(root, mul(spread, ln * 0.4)); p2 = add(add(root, mul(spread, ln * 0.75)), mul(curl, 0.5)); p3 = add(add(root, mul(spread, ln)), curl)
        bn = "tentU" if dy >= 0 else "tentD"
        sh.append(S("horn", id=f"tent{n}", bone=bn, pts=[root + [0.011 - 0.001 * ring], p1 + [0.0095 - 0.001 * ring], p2 + [0.0075], p3 + [0.005], add(p3, mul(spread, 0.01)) + [0]],
                    color="@tent", mirror=True if dz > 1e-6 else None))
        n += 1
eyes = {"at": add(pe, [0.115, 0.025, re * WZ * 0.6 + 0.03]), "from": add(pe, [0.11, 0.02, 0.0]), "r": 0.03, "color": "#14100c", "iris": "#3a3228", "pupil": "round",
        "lid": "@flesh", "sink": 0.55, "bone": "body"}

R = Rig()
R.add("body", None, [0, 0, 0], shape={"shape": "sphere", "size": {"r": 0.4}}, anim={"axis": "z", "deg": 2, "speed": 0.3, "phase": 0})
R.add("tentU", "body", add(pe, [0.11, 0.0, 0]), shape={"shape": "sphere", "size": {"r": 0.03}}, anim={"axis": "z", "deg": 6, "speed": 0.5, "phase": -0.8})
R.add("tentD", "body", add(pe, [0.11, -0.04, 0]), shape={"shape": "sphere", "size": {"r": 0.03}}, anim={"axis": "z", "deg": 6, "speed": 0.5, "phase": -1.9})
d = {
    "name": "nautilus",
    "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/sea2/nautilus.py): a chambered nautilus (Nautilus pompilius), the shell 20 cm across -- a "
              "smooth coiled SHELL, a LOGARITHMIC SPIRAL (the whorl's radius threefold a turn) laid as ellipsoids along it (sl.chain), each whorl "
              "wrapping the one before (involute), the navel closed; cream, banded across with wavy BROWN FLAME STRIPES (paint, each in two stepped "
              "halves) that fade out over the last quarter turn before the opening; the APERTURE faces forward under the front of the coil, the animal "
              "in it: the leathery HOOD (brown, warty, `mottle`) closing the opening's top against the coil, a big simple EYE either side on a short "
              "stalk, MANY slender TENTACLES (`horn`s, no suckers) spreading forward in a bunch on two waving bones, the funnel (hyponome) under them. "
              "A slow SWIMMER (the fish's plumbing: `fly`), rocking a little.",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.6, 2.5], "speed": [0.05, 0.2], "hz": 0.5}},
    "colors": {"shell": "#ece0c6", "stripe": "#8a4a22", "navel": "#3a2a1e", "inner": "#3a2418", "flesh": "#d8c4a8", "hood": "#8a5a3a",
               "tent": "#e8dcc8", "dark": "#100806"},
    "coats": [{"name": "chambered nautilus"}, {"name": "nautilus (dark-striped)", "stripe": "#5a2a14", "hood": "#6a3a24"},
              {"name": "nautilus (pale, faint stripes)", "stripe": "#b07a52", "shell": "#f2ead8", "hood": "#9a6a4a"}],
    "parts": scale_rig(R.parts, L),
}
write("nautilus", L, d, sh, eyes, cell=0.006, tris=(9000, 2600))
