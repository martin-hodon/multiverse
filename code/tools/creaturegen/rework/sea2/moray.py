# MEDITERRANEAN MORAY (Muraena helena), 1.2 m -- and, as coats, a green moray and a dark brown one. What makes it a
# moray and not the eel: a THICK, muscular, laterally compressed body, deepest just behind the head; a BIG HEAD rising
# steeply from a short snout to a high NAPE (the jaw muscles); the MOUTH HELD GAPING -- it breathes by opening and
# closing it -- both jaws lined with sharp hooked TEETH, long fangs in front; TUBULAR NOSTRILS at the snout's tip and
# above the small eyes; a small round gill opening; NO PECTORAL FINS; ONE thick, low, continuous FIN from the nape
# round the tail's tip into the anal fin under the rear half; the skin scaleless, dark brown with crowded YELLOW
# SPOTS and blotches.
# Authored at unit length (snout +0.5, tail -0.5), scaled by L.
import math
from sl import *

L = 1.2
HZ = 0.8
J = [0.32, 0.22, 0.12, 0.02, -0.08, -0.18, -0.28, -0.38]      # (the spine's joints: eight bones behind the head)
XT = -0.5
st = [(0.5, 0.004, -0.006, 0.007), (0.48, 0.014, -0.01, 0.015), (0.44, 0.028, -0.013, 0.025), (0.39, 0.042, -0.02, 0.034), (0.34, 0.05, -0.03, 0.04),
      (0.28, 0.051, -0.035, 0.041), (0.2, 0.049, -0.036, 0.039), (0.1, 0.046, -0.035, 0.036), (-0.05, 0.041, -0.032, 0.031), (-0.2, 0.034, -0.027, 0.024),
      (-0.32, 0.026, -0.02, 0.017), (-0.42, 0.017, -0.013, 0.011), (-0.48, 0.009, -0.007, 0.006), (-0.5, 0.004, -0.003, 0.003)]
top = lambda x: smooth_profile(st, x)[0]; bot = lambda x: smooth_profile(st, x)[1]; hw = lambda x: smooth_profile(st, x)[2]
def bone(x):
    if x >= J[0]: return "body"
    for j in range(len(J) - 1):
        if x >= J[j + 1]: return f"seg{j + 1}"
    return f"seg{len(J)}"
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.05}
sh = loft(st, 34, bone, "@body", ids="trunk", over=2.0, pat="palespots", frame=FR)
# the LOWER JAW on its own bone, hinged under the eye and held open; the mouth's dark inside between the jaws
HX, HY = 0.36, -0.03
jaw = [[0.36, -0.03, 0, 0.016, 0.026], [0.4, -0.029, 0, 0.012, 0.022], [0.44, -0.027, 0, 0.009, 0.017], [0.47, -0.026, 0, 0.007, 0.012], [0.493, -0.025, 0, 0.005, 0.007]]
sh += chain(jaw, "@body", "jaw", bone="jaw", over=1.1, k=0.004, pat="palespots", frame=FR)
sh += [
    S("ell", id="chin", bone="jaw", c=[0.42, -0.036, 0], r=[0.06, 0.008, 0.018], k=0.006, color="@pale"),
    S("ell", id="throat", c=[0.4, -0.018, 0], r=[0.06, 0.008, 0.018], k=0.004, color="@mouth"),
    S("ell", id="gape", c=[0.445, -0.016, 0], r=[0.06, 0.0045, 0.02], k=0.002, color="@mouth", op="sub"),
    S("ell", id="gillhole", c=[0.3, -0.01, hw(0.3) + 0.002], r=[0.006, 0.006, 0.006], k=0.002, color="@dark", op="sub", mirror=True),
    # the TUBULAR NOSTRILS: a short tube at the snout's tip, a longer one above the front of each eye
    S("tube", id="nostril", pts=[[0.488, 0.006, 0.008, 0.0028], [0.503, 0.008, 0.011, 0.0024]], k=0.001, color="@body", mirror=True),
    S("tube", id="nostril2", pts=[[0.445, 0.028, 0.016, 0.003], [0.45, 0.035, 0.018, 0.0026]], k=0.001, color="@body", mirror=True),
    # the brow over the eye and the swelling JAW MUSCLES behind it, to the high nape
    S("ell", id="cheek", c=[0.37, 0.01, 0.022], r=[0.05, 0.03, 0.014], k=0.01, color="@body", mirror=True, pat="palespots", frame=FR),
    S("ell", id="nape", c=[0.31, 0.034, 0], r=[0.06, 0.02, 0.03], k=0.015, color="@body", pat="palespots", frame=FR),
    S("ell", id="belly", c=[0.0, -0.045, 0], r=[0.4, 0.01, 0.03], k=0.001, kc=0.015, color="@pale", op="paint"),
]
# the TEETH: hooked, pointing back -- a row along each jaw's rim, two long FANGS at the upper jaw's front
for i, x in enumerate([0.48, 0.465, 0.45, 0.435, 0.42, 0.405, 0.39]):
    z = surf_z(st, x, -0.012, -0.004) * 0.75
    sh.append(S("horn", id=f"toothU{i}", pts=[[x, -0.01, z, 0.0026], [x - 0.0015, -0.0155, z, 0.0016], [x - 0.003, -0.019, z * 0.95, 0]], color="@tooth", mirror=True))
for i, x in enumerate([0.475, 0.46, 0.445, 0.43, 0.415, 0.4]):
    a = math.radians(-6)                                         # (the jaw's rest gape about its hinge)
    z = 0.75 * (0.012 + (0.026 - 0.012) * (0.493 - x) / 0.133) * 0.62
    y = -0.026 + 0.004 + (x - 0.47) * 0.04
    sh.append(S("horn", id=f"toothL{i}", bone="jaw", pts=[[x, y - 0.002, z, 0.0025], [x - 0.0015, y + 0.0035, z, 0.0015], [x - 0.0025, y + 0.0075, z * 0.95, 0]], color="@tooth", mirror=True))
sh.append(S("horn", id="fang", pts=[[0.493, -0.004, 0.003, 0.003], [0.492, -0.012, 0.0035, 0.002], [0.488, -0.02, 0.003, 0]], color="@tooth", mirror=True))
# THE ONE CONTINUOUS FIN: low and thick-skinned, from the nape down the whole back, round the tail's tip and forward
# under the rear half as the anal fin -- one membrane, each point on the spine bone under it
hd = lambda x: 0.016 + 0.008 * min(1, (0.3 - x) / 0.5) if x < 0.3 else 0.0
ha = lambda x: 0.017 if x < -0.02 else 0.0
up = [[x, top(x) + hd(x), 0] for x in [0.29] + [0.25 - 0.05 * i for i in range(15)]]
xs_a = [-0.47 + 0.05 * i for i in range(10)]
outline = [[0.32, top(0.32) - 0.004, 0]] + up + [[-0.505, 0.018, 0], [-0.53, 0.006, 0], [-0.535, -0.003, 0], [-0.505, -0.016, 0]] + [[x, bot(x) - ha(x), 0] for x in xs_a]
outline += [[-0.01, bot(-0.01) + 0.002, 0]] + [[x, bot(x) + 0.003, 0] for x in reversed(xs_a[:-1])] + [[-0.49, 0.0, 0]]
outline += [[x, top(x) - 0.003, 0] for x in [-0.45 + 0.05 * i for i in range(15)]]
sh += F(outline, "@fin", "fin", bone=bone, smooth=0, r=0.0035, pat="palespots", frame=FR)
eyes = {"at": [0.425, 0.026, 0.02], "from": [0.42, 0.022, 0.0], "r": 0.008, "color": "#080604", "iris": "#c8b048", "pupil": "round", "lid": "@body", "sink": 0.3, "bone": "body"}

R = Rig()
R.add("body", None, [0, 0, 0], shape=tube_part([0.5, 0, 0], [J[0], 0, 0], 0.04, 0.04))
R.add("jaw", "body", [HX, HY, 0], rot=[0, 0, -6], shape=tube_part([0, 0, 0], [0.13, 0, 0], 0.015, 0.006), anim={"axis": "z", "deg": 5, "speed": 0.35, "phase": 0})
par, px = "body", 0.0
for j, x in enumerate(J):
    nx = J[j + 1] if j + 1 < len(J) else XT
    R.add(f"seg{j + 1}", par, [x - px, 0, 0], shape=tube_part([0, 0, 0], [nx - x, 0, 0], 0.04 - 0.004 * j),
          anim={"axis": "y", "deg": 3 if j == 0 else 6 + 0.6 * j, "speed": HZ, "phase": -0.65 * j})
    par, px = f"seg{j + 1}", x
d = {
    "name": "moray",
    "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/sea2/moray.py; base: the eel's spine of nine bones): a Mediterranean moray (Muraena helena), "
              "1.2 m -- a THICK, muscular, compressed body, deepest behind the head (a loft of 34 ellipsoids on the spine's bones); a BIG HEAD rising steeply "
              "from a short snout to a high NAPE over swollen jaw muscles; the MOUTH HELD GAPING, the lower jaw on its own bone opening and closing as it "
              "breathes, the inside dark, both jaws lined with hooked TEETH and two long FANGS in front (`horn`s); TUBULAR NOSTRILS at the snout's tip "
              "and above the small yellow-ringed eyes; a small round gill hole; NO PECTORAL FINS; ONE low, thick, CONTINUOUS FIN from the nape round "
              "the tail's tip into the anal fin under the rear half (one membrane, each point on the spine bone under it); scaleless, dark brown "
              "crowded with YELLOW SPOTS (the coat pattern `palespots`). A SWIMMER (the fish's plumbing: `fly`), the anguilliform wave down its spine.",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.1, 0.8], "speed": [0.15, 0.5], "hz": HZ}},
    "colors": {"body": "#3e2e1e", "back": "#2a1e12", "pale": "#6a5432", "fin": "#3a2a1a", "mouth": "#3a1a16", "tooth": "#f0ece0", "dark": "#0a0604"},
    "coats": [{"name": "Mediterranean moray"}, {"name": "green moray (mottled)", "body": "#4a5a22", "back": "#323e16", "pale": "#7a8a3a", "fin": "#46561e"},
              {"name": "moray (yellow-mottled)", "body": "#6a5a22", "back": "#4a3e16", "pale": "#9a8a40", "fin": "#66561e"},
              {"name": "moray (dark brown)", "body": "#2a1e14", "back": "#1a120a", "pale": "#4a3a26", "fin": "#261a10"}],
    "parts": scale_rig(R.parts, L),
}
write("moray", L, d, sh, eyes, cell=0.0028, tris=(6000, 1800), shade={"back": "@back", "belly": "@pale", "k": 0.02, "at": 0.0, "mode": "mix", "tol": 0.3})
