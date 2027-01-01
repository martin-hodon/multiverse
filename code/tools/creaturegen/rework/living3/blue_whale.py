# THE BLUE WHALE (Balaenoptera musculus), a grown animal, 25 m (2026-12-21, rework/living3/blue_whale.py -- written whole
# by it): on the humpback's and sperm whale's plan (sc/sea3/gen/cetlib.py via rework/bigmam/bigD_lib.py: trunk tubes,
# faired fin sheets, imported) and made a rorqual -- VERY LONG and SLIM (the depth a seventh of the length, the
# humpback's a quarter), streamlined, the stock long and laterally flattened; the HEAD a quarter of the length, BROAD
# and FLAT, U-shaped seen from above, one low median ridge down the rostrum to a raised SPLASHGUARD before the paired
# blowholes; the lower jaw bowed out wider than the rostrum; the THROAT PLEATS -- some 60-90 grooves from the chin back
# to the navel (paint tubes laid on the skin, a pale groove floor between dark ribs); slim pointed FLIPPERS, an eighth of
# the length; a TINY DORSAL FIN far back (three quarters of the way to the flukes); broad triangular FLUKES, a quarter of
# the length across, a straight trailing edge and a small notch. Mottled BLUE-GREY, paler blotches (coatpat 29 `mottle`
# at a whale's size), the belly a shade paler (yellowish where diatoms film it: a coat); the flippers' undersides pale.
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "bigmam"))
from bigD_lib import *          # noqa: F401,F403 (cet_rig, trunk, keels, paint, wet, S, oell, frame, flipper_sheet, dorsal_sheet, fluke_sheet2, write_to)
sys.path.insert(0, HERE)
from l3lib import index, check, shot, face   # noqa: E402

L, XS = 25.0, 8.0
X = lambda s: XS - s * L
sx = lambda x: (XS - x) / L
HZ = 0.22
XT = [X(0.6), X(0.74), X(0.86), X(0.94)]
XH = X(0.23)
PECT = [X(0.3), -1.25, 1.55]
R, bone_x = cet_rig(XH, PECT, XT, HZ, 1.7, 1.5, pect_deg=3.0, degs=(2.0, 4.0, 7.0, 12.0), color="@skin")

def tab(T, s, k=1):
    if s <= T[0][0]: return T[0][k]
    if s >= T[-1][0]: return T[-1][k]
    for i in range(len(T) - 1):
        if T[i][0] <= s <= T[i + 1][0]: break
    p0, p1, p2, p3 = T[max(0, i - 1)][k], T[i][k], T[i + 1][k], T[min(len(T) - 1, i + 2)][k]
    t = (s - T[i][0]) / (T[i + 1][0] - T[i][0])
    return 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)

PAT = None   # (coatpat 29 `mottle` tried in round 1: its dark net between cells read as a reptile's crackle -- the vertex mottle and pale blotch paints below instead)
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 2.2}   # (the mottle's measure: blotches ~1.2 m, fine ~.5 m)
# THE TRUNK behind the head (s, top, bottom, half width): slim, deepest a third back (3.6 m with the throat), the back
# almost straight, the stock long and narrowing evenly, flattened from the sides
TS = [(0.18, 0.74, -1.3, 1.45), (0.24, 1.0, -1.52, 1.62), (0.31, 1.2, -1.62, 1.7), (0.38, 1.3, -1.6, 1.68), (0.46, 1.3, -1.46, 1.56),
      (0.54, 1.22, -1.24, 1.36), (0.62, 1.08, -0.99, 1.1), (0.7, 0.9, -0.74, 0.82), (0.77, 0.73, -0.55, 0.58), (0.83, 0.58, -0.41, 0.4),
      (0.88, 0.45, -0.3, 0.28), (0.92, 0.34, -0.21, 0.2), (0.95, 0.26, -0.15, 0.145), (0.975, 0.18, -0.09, 0.1)]
# (2026-12-29: ONE `sweep` from the head to the flukes, its section an ellipse as deep and as wide as the table says --
#  it was a round tube a bone, each blended 0.6 m into the next: every overlap swelled, and with six short keels on top
#  the stock, 0.5 m thick, came out a string of beads)
def sec(x):
    s = sx(x); t, b, w = (tab(TS, s, k) for k in (1, 2, 3)); return (t + b) / 2, (t - b) / 2, w
back = lambda x: sec(x)[0] + sec(x)[1]
belly = lambda x: sec(x)[0] - sec(x)[1]
def surf_z(x, y, out=0.0):
    yc, h, w = sec(x); return w * math.sqrt(max(0.0, 1 - ((y - yc) / h) ** 2)) + out
NS = 30; tp = []
for i in range(NS + 1):
    x = X(TS[0][0] + (TS[-1][0] - TS[0][0]) * i / NS); yc, h, w = sec(x)
    tp.append([round(x, 3), round(yc, 4), 0, round(w, 4), round(h / w, 4)])
sh = [S("sweep", id="trunk", bone="head", pts=tp, k=0.3, color="@skin")]
sh[0].pop("bone", None)
sh[0].update(bones=["head", "body", "tail1", "tail2", "tail3", "fluke"], knotsAt=[round((tp[0][0] - XH) / (tp[0][0] - tp[-1][0]), 4)], spread=0.8)

# THE THROAT: the pleated pouch from the chin to the navel, under the jaw and the chest (s, its bottom, radius)
TH = [(0.0, -0.6, 0.3), (0.04, -0.98, 0.55), (0.09, -1.35, 0.85), (0.15, -1.68, 1.1), (0.22, -1.9, 1.3), (0.3, -2.0, 1.42),
      (0.38, -1.95, 1.42), (0.45, -1.78, 1.3), (0.51, -1.52, 1.1), (0.55, -1.25, 0.85)]
for j, (s0, s1, bn) in enumerate([(0.0, sx(XH) + 0.02, "head"), (sx(XH) - 0.02, 0.55, "body")]):
    n = int((s1 - s0) / 0.012) + 2
    pts = []
    for i in range(n):
        s = s0 + (s1 - s0) * i / (n - 1); r = tab(TH, s, 2)
        pts.append([X(s) - (0.3 if s == 0 else 0), tab(TH, s, 1) + r, 0, r])
    sh.append(S("tube", id=f"throat{j}", bone=bn, pts=pts, k=0.4, color="@skin"))

# THE HEAD: the ROSTRUM a broad flat plate, U-shaped from above, its top rising gently back to the splashguard; under it
# the LOWER JAW -- two bowed rami a little wider than the rostrum and a little ahead of it, their tops the MOUTH LINE
# (nearly straight, rising a little, dropping at the corner under the eye)
RX, RY, RZ, RC, RSL = 3.1, 0.36, 1.42, [X(0.115), 0.1, 0], 0.13
ru, rv, rw = frame([1, -RSL, 0], [0, 1, 0])
sh.append(oell("rostrum", RC, [RX, RY, RZ], ru, rv, rw, bone="head", k=0.35, color="@skin"))
def rost_top(x):
    u = (x - RC[0]) / RX
    return -1e9 if abs(u) >= 1 else RC[1] - RSL * (x - RC[0]) + RY * math.sqrt(1 - u * u)
LIP = [(0.0, -0.4), (0.04, -0.3), (0.09, -0.2), (0.14, -0.12), (0.18, -0.1), (0.205, -0.2), (0.222, -0.42)]
WJ = [(0.0, 0.3), (0.03, 0.78), (0.07, 1.18), (0.12, 1.45), (0.17, 1.55), (0.222, 1.5)]
RJ = [(0.0, 0.28), (0.04, 0.36), (0.1, 0.44), (0.16, 0.5), (0.222, 0.5)]
pts = []
for i in range(26):
    s = 0.222 * i / 25; r = tab(RJ, s)
    pts.append([X(s) - (0.3 if i == 0 else 0), tab(LIP, s) - r, max(0.0, tab(WJ, s) - r), r])
sh.append(S("tube", id="ramus", bone="head", pts=pts, k=0.18, color="@skin", mirror=True))
trunk_top = lambda x: back(x)
def head_top(x):
    return max(rost_top(x), trunk_top(x) if sx(x) >= 0.18 else -1e9, tab(LIP, sx(x)) if sx(x) <= 0.222 else -1e9)
top = lambda x: head_top(x) if sx(x) < 0.3 else back(x)
# the MEDIAN RIDGE down the rostrum and the SPLASHGUARD before the blowholes
BX = X(0.165)
rp = [[X(s), head_top(X(s)) - 0.02, 0, 0.09 + 0.08 * s / 0.16] for s in (0.015, 0.04, 0.07, 0.1, 0.13, 0.155)]
sh.append(S("tube", id="ridge", bone="head", pts=rp, k=0.12, color="@skin"))
sh.append(S("ell", id="guard", bone="head", c=[BX + 0.3, head_top(BX + 0.3) + 0.05, 0], r=[0.42, 0.2, 0.5], k=0.2, color="@skin"))
sh.append(oell("blow", [BX - 0.05, head_top(BX) + 0.06, 0.14], [0.3, 0.08, 0.06], *frame(norm([1, 0, -0.3]), [0, 1, 0]), bone="head", k=0.04,
               color="@dark", op="sub", mirror=True))
# the THROAT PLEATS: grooves from under the chin back to the navel, round the pouch up to the jaw's line; each a thin
# pale paint tube laid along the skin (the groove's floor) -- spaced 0.3 m, the ribs between them the skin's own
def throat_pt(s, a):
    """the throat's skin at s, angle a from the bottom (0) round toward the side (radians)"""
    r = tab(TH, s, 2); yb = tab(TH, s, 1)
    return [X(s), yb + r - r * math.cos(a), r * math.sin(a)]
NP = 8
for i in range(NP):
    a = (i + 0.5) / NP * 1.25
    s0 = 0.012 + 0.03 * (a / 1.25) ** 2; s1 = 0.53 - 0.08 * (a / 1.25)
    pp = []
    for j in range(16):
        s = s0 + (s1 - s0) * j / 15
        p = throat_pt(s, a); pp.append([round(p[0], 3), round(p[1] - 0.05 * math.cos(a), 3), round(p[2] + 0.05 * math.sin(a), 3), 0.075])
    sh.append(S("tube", id=f"pleat{i}", bone="body", pts=pp, op="paint", kc=0.05, color="@pleat", mirror=True))

# THE DORSAL FIN: TINY (0.33 m) and swept, three quarters of the way back
FB0, FB1 = X(0.735), X(0.762)
xm = (FB0 + FB1) / 2
base_y = back(xm) - 0.02
f_le = lambda t: lerpf(FB0 + 0.05, FB1 - 0.22, t ** 0.75) + 0.15 * (1 - t) ** 3
f_te = lambda t: lerpf(FB1 - 0.02, FB1 - 0.28, t ** 0.55)
f_y = lambda t: base_y + t * 0.36
sh.append(dorsal_sheet("fin", bone_x(xm), back, f_le, f_te, f_y, (FB1 - 0.34, f_y(1.0) + 0.02), 0.14, "@skin", sink=0.12, slope=0.5,
                       n=40, rows=7, le_max=0.9, fair={"r": 0.2}))

# THE FLIPPERS: slim, pointed, 3 m (an eighth of the length), set low just behind the head, pale beneath
sd = norm([-0.55, -0.42, 0.72]); cdir = [1.0, 0.05, 0.25]
FLEN = 3.0
fchord = lambda t: 0.62 * (1 - 0.72 * t ** 1.15) + 0.03
root = [PECT[0] + 0.1, PECT[1], surf_z(PECT[0] + 0.1, PECT[1]) - 0.15]
sh.append(flipper_sheet("pect", "pectL", root, sd, cdir, FLEN, fchord, 0.18, "@skin", le_off=lambda t: 0.05 * math.sin(math.pi * t),
                        sweep=lambda t: 0.25 * t * t, sink=0.15, fair={"r": 0.16}, n=96, m=40))
sh.append(paint("pectPale", [PECT[0] - 0.6, PECT[1] - 0.8, PECT[2] + 1.1], [1.4, 0.35, 1.1], "@belly", k=0.05, kc=0.3, bone="pectL"))

# THE FLUKES: 6.4 m across, broad and triangular, the trailing edge nearly straight, a small notch
SP = 3.2
fl_le = lambda z: X(0.94) - 1.3 * (z / SP) ** 1.25 + 0.4 * math.exp(-z / 0.15)
fl_te = lambda z: X(1.0) + 0.3 * math.exp(-z / 0.2) - 0.25 * (z / SP) + 0.08 * math.sin(math.pi * min(1.0, z / SP))
sh.append(fluke_sheet2("flukes", "fluke", fl_le, fl_te, lambda z: 0.05 - 0.1 * (z / SP) ** 2, SP, (fl_te(SP) - 0.15, SP + 0.03), X(0.94) + 0.15, 0.14,
                       0.24, "@skin", n=72, rows=8, nz=18, fair={"r": 0.22}, swell=[0.25, 0.6]))

# THE MOTTLING: pale grey blotches scattered over the back and flanks (paints on the skin), denser behind the flippers
rng = random.Random(5)
for i in range(120):
    sv = rng.uniform(0.12, 0.9); x = X(sv)
    if sv < 0.19: continue
    a = rng.uniform(0.15, 1.5)   # (from the top down the side)
    yc = (back(x) + belly(x)) / 2; rr = (back(x) - belly(x)) / 2
    y = yc + rr * math.cos(a); z = surf_z(x, y)
    if z <= 0.05: continue
    sz = rng.uniform(0.12, 0.34) * (0.5 + 0.5 * min(1.0, rr / 1.4))
    sh.append(paint(f"blotch{i}", [round(x, 3), round(y, 3), round(z, 3)], [round(sz * rng.uniform(1.0, 2.2), 3), round(sz, 3), round(sz, 3)], "@blotch" if i % 3 else "@blotch2",
                    k=0.05, kc=round(sz * 0.6, 3), rot=[0, 0, round(rng.uniform(-30, 30), 1)], mirror=True))
# THE COLOURS: blue-grey above (the mottle's blotches), a shade paler below; the pleats' floors pale
wet(sh, 0.18)
d = {
    "name": "blue-whale",
    "_about": ("THE BLUE WHALE (Balaenoptera musculus; 2026-12-21, code/tools/creaturegen/rework/living3/blue_whale.py -- written whole by it, on the "
               "humpback's and sperm whale's plan: sc/sea3/gen/cetlib.py via rework/bigmam/bigD_lib.py): 25 m -- VERY LONG and SLIM (the depth a "
               "seventh of the length), streamlined, the stock long and flattened from the sides; the HEAD a quarter of the length, broad and "
               "FLAT, U-shaped from above, one low median ridge down the rostrum to a raised SPLASHGUARD before the paired blowholes; the lower "
               "jaw bowed wider than the rostrum; the THROAT PLEATS (grooves from the chin to the navel: paint tubes on the skin); slim pointed "
               "flippers (3 m), pale beneath; a TINY DORSAL FIN three quarters of the way back; broad triangular flukes 6.4 m across, a small "
               "notch. MOTTLED BLUE-GREY with paler blotches (coatpat `mottle` at a whale's size), the belly a shade paler. Coats: blue-grey; "
               "pale (a lighter grey); diatom-filmed (the belly yellowish: the 'sulphur-bottom'). A swimmer (`fly`); its tail pitches."),
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [3, 10], "speed": [1.6, 2.6], "hz": HZ}},
    "colors": {"skin": "#5a6c7e", "belly": "#8e9aa6", "dark": "#1e2228", "pleat": "#a4aeb8", "blotch": "#6c7e90", "blotch2": "#7a8a9c"},
    "coats": [{"name": "blue-grey"}, {"name": "blue-grey"}, {"name": "pale", "skin": "#6c7c8c", "belly": "#a0aab4", "blotch": "#7e8e9e", "blotch2": "#8a98a8"},
              {"name": "diatom-filmed (sulphur-bottom)", "belly": "#a8a280", "pleat": "#b8b294"}],
    "parts": R.parts,
    "sculpt": {
        "keep": [],
        "mottle": {"amount": 0.12, "scale": 1.6},
        "shade": {"back": "#4e5f70", "belly": "#8e9aa6", "k": 0.6, "at": -0.5, "mode": "mix", "on": "@skin", "tol": 0.2},
        "mesh": {"cell": 0.09, "tris": [16000, 4500], "focus": {"head": 2}, "far": 60},
        "shape": sh,
        "eyes": {"at": [X(0.228), -0.18, 1.5], "from": [X(0.228), -0.18, 0], "r": 0.06, "color": "#060606", "iris": "#2a1c12", "pupil": "round",
                 "lid": False, "sink": 0.4, "socket": 1.05, "bone": "head"},
    },
}
write_to("sea/blue-whale", d)
index("creatures/sea/blue-whale", "creatures/sea/")
check("creatures/sea/blue-whale")
if "--shot" in sys.argv:
    shot("creatures/sea/blue-whale", "blue-whale", views="side,q,top")
    face("creatures/sea/blue-whale", "blue-whale", X(0.12), -0.3, 7.0, look=(1.2, 0.35, 1.2))
    face("creatures/sea/blue-whale", "blue-whale_under", X(0.25), -1.5, 9.0, look=(0.6, -1.0, 1.0))
