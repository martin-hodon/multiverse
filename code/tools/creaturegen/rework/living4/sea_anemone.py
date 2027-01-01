# THE SEA ANEMONE (2026-12-21, rework/living4/sea_anemone.py), written whole with rework/sea2/sl.py (imported) the way
# sea_urchin.py is, at unit column diameter, scaled to 7 cm: the BEADLET ANEMONE (Actinia equina) of the rock pools, and
# as coats (params `long`) the SNAKELOCKS ANEMONE (Anemonia viridis) and the MAGNIFICENT SEA ANEMONE (Heteractis magnifica,
# the clownfish's host). What makes an anemone: a soft COLUMN standing on its PEDAL DISC (a sucker on the rock, wider than
# the column), at its top the flat ORAL DISC with the slit MOUTH in the middle, and round the disc's rim RINGS of
# TENTACLES -- the beadlet's short, stout, tapering, many (~100 in five rings), curving out and up like a flower, with the
# blue BEADS (acrorhagi) round the column's top under them; the snakelocks' and the magnificent's LONG, slender and wavy,
# fewer, waving. A polyp: it grips the rock (`print: none`) and sways its crown on one bone.
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sea2"))
from sl import S, Rig, scale_rig, write, add, mul, norm   # noqa: E402
import l4lib   # noqa: E402
l4lib.OUT = "/home/martin/store/apps/multiverse/temp/shots/living5/"

L = 0.07
H = 0.62                    # (the column's height, unit diameter)
sh = [
    S("ell", id="pedal", c=[0, 0.05, 0], r=[0.6, 0.08, 0.6], k=0.06, color="@foot"),
    # the COLUMN: three flattened ellipsoids stacked and blended (a tube's capsule caps bulged out above the disc and
    # under the foot; sl.scale_shape leaves a cone's ra/rb unscaled)
    S("ell", id="column0", c=[0, 0.16, 0], r=[0.46, 0.16, 0.46], k=0.08, color="@body"),
    S("ell", id="column1", c=[0, 0.33, 0], r=[0.45, 0.16, 0.45], k=0.08, color="@body"),
    S("ell", id="column2", c=[0, H - 0.12, 0], r=[0.44, 0.14, 0.44], k=0.08, color="@body"),
    S("ell", id="capitulum", c=[0, H, 0], r=[0.5, 0.08, 0.5], k=0.06, color="@body"),
    S("ell", id="disc", c=[0, H + 0.1, 0], r=[0.4, 0.09, 0.4], k=0.03, color="@disc", op="sub"),
    S("ell", id="discPaint", c=[0, H + 0.04, 0], r=[0.42, 0.06, 0.42], k=0.001, kc=0.02, color="@disc", op="paint"),
    S("ell", id="mouth", c=[0, H + 0.03, 0], r=[0.1, 0.04, 0.035], k=0.01, color="@mouth", op="sub"),
    S("ell", id="lips", c=[0, H + 0.01, 0], r=[0.14, 0.04, 0.06], k=0.001, kc=0.01, color="@mouth", op="paint"),
    # the column's faint vertical lines (the mesenteries showing through), paint
]
for i in range(12):
    a = 2 * math.pi * i / 12
    sh.append(S("ell", id=f"line{i}", c=[0.46 * math.cos(a), H * 0.4, 0.46 * math.sin(a)], r=[0.02, 0.24, 0.02], rot=[0, -math.degrees(a), 0],
                k=0.001, kc=0.01, color="@lines", op="paint"))
# the beadlet's BEADS (acrorhagi): a ring of blue knobs round the column's top, under the tentacles
for i in range(24):
    a = 2 * math.pi * (i + 0.5) / 24
    sh.append(S("ell", id=f"bead{i}", c=[0.49 * math.cos(a), H - 0.03, 0.49 * math.sin(a)], r=[0.035, 0.035, 0.035], k=0.01, color="@bead", when="short"))
rng = random.Random(7)
# the BEADLET's TENTACLES: five rings, short and stout, curving out and up from the disc's rim (horns on the crown bone)
n = 0
for ring, (rr, cnt, Ln, r0, lean) in enumerate(((0.16, 12, 0.24, 0.032, 0.35), (0.22, 16, 0.3, 0.035, 0.6), (0.28, 20, 0.34, 0.036, 0.85),
                                                 (0.34, 24, 0.36, 0.036, 1.05), (0.4, 28, 0.32, 0.034, 1.25))):
    for i in range(cnt):
        a = 2 * math.pi * (i + 0.5 * (ring % 2)) / cnt + rng.uniform(-0.05, 0.05)
        ca, sa = math.cos(a), math.sin(a)
        Lk = Ln * rng.uniform(0.85, 1.1)
        pts = []
        for k in range(5):
            t = k / 4
            out = rr + Lk * math.sin(lean * t) * (0.55 + 0.45 * t)
            up = H + 0.02 + Lk * math.cos(lean * t) * t * 0.9
            pts.append([round(out * ca, 4), round(up, 4), round(out * sa, 4), round(r0 * (1 - t) ** 0.7 + 0.006 if k < 4 else 0.0, 4)])
        pts[0][1] -= 0.04
        sh.append(S("horn", id=f"tent{n}", bone="crown", pts=pts, color="@tent", tip="@tip", tipAt=0.6, when="short", strand=True, n=3, sides=6))
        n += 1
# the LONG TENTACLES (snakelocks, magnificent): three rings, slender and wavy, waving up and out (strands)
m = 0
for ring, (rr, cnt, Ln) in enumerate(((0.2, 14, 0.9), (0.3, 20, 1.05), (0.4, 26, 1.0))):
    for i in range(cnt):
        a = 2 * math.pi * (i + 0.5 * (ring % 2)) / cnt + rng.uniform(-0.06, 0.06)
        ca, sa = math.cos(a), math.sin(a); ph = rng.uniform(0, 6.28)
        Lk = Ln * rng.uniform(0.8, 1.15); lean = 0.5 + 0.5 * ring + rng.uniform(-0.2, 0.2)
        pts = []
        for k in range(8):
            t = k / 7
            out = rr + Lk * math.sin(lean * t) * (0.5 + 0.5 * t)
            up = H + 0.02 + Lk * math.cos(lean * t) * t * 0.85
            wv = 0.06 * math.sin(t * 7 + ph) * t
            pts.append([round(out * ca - wv * sa, 4), round(up, 4), round(out * sa + wv * ca, 4), round(0.022 * (1 - t) ** 0.6 + 0.005 if k < 7 else 0.0, 4)])
        pts[0][1] -= 0.04
        s = S("horn", id=f"long{m}", bone="crown", pts=pts, color="@tent", tip="@tip", tipAt=0.7, when="long", strand=True, n=3, sides=5)
        if m % 2 == 0: s["far"] = True
        sh.append(s); m += 1
R = Rig()
R.add("body", None, [0, 0, 0], shape={"shape": "sphere", "size": {"r": 0.08}})
R.add("crown", "body", [0, H, 0], shape={"shape": "sphere", "size": {"r": 0.06}}, anim={"axis": "x", "deg": 4, "speed": 0.4, "phase": 0})
d = {
    "name": "sea-anemone",
    "_about": ("THE SEA ANEMONE (2026-12-21, code/tools/creaturegen/rework/living4/sea_anemone.py, with rework/sea2/sl.py): the BEADLET ANEMONE, "
               "Actinia equina, 7 cm across -- a soft COLUMN on a wider PEDAL DISC gripping the rock, the flat ORAL DISC on top with the slit "
               "MOUTH, %d short stout tapering TENTACLES in five rings curving out and up like a flower, the ring of blue BEADS (acrorhagi) "
               "round the column's top; faint vertical lines down the column. Coats (params `long`: %d long, slender, wavy tentacles, sharp.js "
               "strands): the SNAKELOCKS ANEMONE (Anemonia viridis: green, the tips violet) and the MAGNIFICENT SEA ANEMONE (Heteractis "
               "magnifica, the clownfish's host: a red column, yellow-brown tentacles with pale tips). The crown sways on one bone; it "
               "grips the rock (`print: none`). Coats: red beadlet, green beadlet, snakelocks, magnificent. Region: europe (the Atlantic "
               "rock pools: Ireland, Brittany, Cornwall), mediterranean (the snakelocks); the magnificent: the Indo-Pacific reefs.") % (n, m),
    "kind": "parts",
    "facet": False,
    "flags": {"print": "none"},
    "params": {"short": True, "long": False},
    "colors": {"foot": "#8a1a1a", "body": "#a01c1c", "disc": "#b42424", "mouth": "#5a0c10", "lines": "#8c1618", "bead": "#3a62d0",
               "tent": "#b82424", "tip": "#d23a34"},
    "coats": [{"name": "red beadlet"}, {"name": "red beadlet"},
              {"name": "green beadlet", "foot": "#3a5a2a", "body": "#4a6a2e", "disc": "#5a7a34", "lines": "#3e5a26", "tent": "#5e8034", "tip": "#7a9a44",
               "mouth": "#2a3a18"},
              {"name": "snakelocks", "params": {"short": False, "long": True}, "foot": "#6a6a4a", "body": "#7a7a52", "disc": "#8a8a5a",
               "lines": "#6a6a44", "tent": "#7aa844", "tip": "#b46ab0", "mouth": "#4a4a2a"},
              {"name": "magnificent (clownfish host)", "params": {"short": False, "long": True}, "foot": "#a8283a", "body": "#c02a40",
               "disc": "#c8a868", "lines": "#a02234", "tent": "#c0a45c", "tip": "#f0e0b0", "mouth": "#7a4a2a"}],
    "parts": scale_rig(R.parts, L),
}
write("sea-anemone", L, d, sh, None, cell=0.014, tris=(6000, 1800))
l4lib.finish("creatures/sea/sea-anemone", "creatures/sea/", views="side,q,top")
if "--shot" in sys.argv: l4lib.shot("creatures/sea/sea-anemone", "sea-anemone_snakelocks", "q,side", dress={"coat": 3})
