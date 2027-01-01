# THE PORTUGUESE MAN O' WAR (Physalia physalis; 2026-12-21, rework/living4/man_o_war.py), written whole with
# rework/sea2/sl.py (imported) the way sea2/jellyfish.py is, at unit float length, scaled to 25 cm. Not a jellyfish but a
# SIPHONOPHORE -- a colony; what makes it one: the GAS FLOAT (the pneumatophore) riding on the surface, an elongated
# translucent blue-violet BLADDER, the front end turned up into a blunt point; along its top the CREST, a wavy pink-violet
# SAIL it sets to the wind; under it the CLUSTERS of polyps (the feeding and reproductive zooids) in blue and purple
# knots; and from them the TENTACLES -- many hanging deep blue strands, a few far longer than the rest (10 m and more in
# life; here 1.6 m), beaded with the batteries of stinging cells, and some short ones curled up under the float.
# The engine has no translucency: the float is a pale blue solid, pinker toward the crest's edge.
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sea2"))
from sl import S, F, Rig, scale_rig, write, add, sub, mul, norm   # noqa: E402
import l4lib   # noqa: E402
l4lib.OUT = "/home/martin/store/apps/multiverse/temp/shots/living5/"

L = 0.25
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.2}
sh = [
    # the FLOAT: an elongated bladder, a little flattened at the sides, the front end turned up into a blunt point
    S("ell", id="float", c=[0.0, 0.14, 0], r=[0.46, 0.16, 0.15], rot=[0, 0, 4], k=0.04, color="@float"),
    S("ell", id="floatHead", c=[0.4, 0.22, 0], r=[0.16, 0.11, 0.095], rot=[0, 0, 34], k=0.05, color="@float"),
    S("ell", id="floatTip", c=[0.53, 0.32, 0], r=[0.09, 0.05, 0.05], rot=[0, 0, 48], k=0.03, color="@float"),
    S("ell", id="floatTail", c=[-0.4, 0.12, 0], r=[0.12, 0.13, 0.12], k=0.06, color="@float"),
    # the float's colour deepening below (where it sits in the water) and pinking up toward the crest
    S("ell", id="floatLow", c=[0, -0.02, 0], r=[0.6, 0.1, 0.4], k=0.001, kc=0.05, color="@floatLow", op="paint"),
    S("ell", id="floatTop", c=[0, 0.3, 0], r=[0.5, 0.05, 0.4], k=0.001, kc=0.04, color="@crestLow", op="paint"),
]
# the CREST: one wavy sail along the top, highest a little behind the middle, its edge scalloped
top = lambda x: 0.14 + 0.16 * math.sqrt(max(0.0, 1 - (x / 0.47) ** 2)) - 0.02
outline = []
for i in range(15):                                  # (the free edge, front to back, wavy)
    x = 0.36 - 0.74 * i / 14
    h = 0.27 * math.sin(math.pi * (i + 0.6) / 15.2) ** 0.7 + 0.022 * math.sin(i * 2.1)
    outline.append([x, top(x) + h, 0.012 * math.sin(i * 1.4)])
outline += [[x, top(x) - 0.02, 0] for x in (-0.34, -0.2, 0.0, 0.2, 0.32)]   # (the root along the float's top, back to front)
sh += F(outline, "@crest", "crest", bone="body", rays=False, r=0.004)
for i in range(6):                                   # (the crest's pleats: fine radial ridges, paint)
    x = 0.24 - 0.1 * i
    sh.append(S("ell", id=f"pleat{i}", c=[x, top(x) + 0.08, 0], r=[0.006, 0.09, 0.05], rot=[0, 0, -10 + 4 * i], k=0.001, kc=0.006, color="@crestEdge", op="paint"))
sh.append(S("ell", id="crestEdge", c=[0, 0.48, 0], r=[0.5, 0.06, 0.2], k=0.001, kc=0.03, color="@crestEdge", op="paint"))
# the POLYP CLUSTERS under the float: knots of small blue and violet zooids
rng = random.Random(11)
n = 0
for cx in (-0.28, -0.16, -0.04, 0.08, 0.2):
    for j in range(7):
        p = [cx + rng.uniform(-0.05, 0.05), -0.02 - rng.uniform(0.0, 0.09), rng.uniform(-0.08, 0.08)]
        r = rng.uniform(0.022, 0.04)
        sh.append(S("ell", id=f"polyp{n}", c=[round(v, 4) for v in p], r=[r, r * 1.3, r], k=0.012, color="@polyp" if j % 3 else "@polyp2"))
        n += 1
# the TENTACLES: long hanging strands (horn strands), a few far longer; and short curled ones under the float
tn = 0
for i in range(22):
    x0 = -0.3 + 0.5 * rng.random(); z0 = rng.uniform(-0.07, 0.07)
    long_ = i < 4
    Ln = rng.uniform(5.0, 6.4) if long_ else (rng.uniform(1.6, 3.2) if i < 14 else rng.uniform(0.35, 0.7))
    pts = []
    m = 9 if Ln > 1 else 5
    for k in range(m):
        t = k / (m - 1)
        y = -0.08 - Ln * t
        drift = (0.25 if long_ else 0.12) * math.sin(t * 2.4 + i) * t
        curl = 0.0 if Ln > 1 else 0.12 * math.sin(t * 5 + i)
        pts.append([round(x0 - 0.35 * t * (Ln / 6) + drift + curl, 4), round(y, 4), round(z0 + 0.12 * math.sin(t * 3.1 + i * 0.7) * t, 4),
                    round(0.016 * (1 - t) + 0.005, 4) if k < m - 1 else 0.0])
    s = S("horn", id=f"tent{tn}", bone="tentA" if i % 2 else "tentB", pts=pts, color="@tent", tip="@tentTip", tipAt=0.5, strand=True, n=2, sides=4)
    if i % 3 == 0: s["far"] = True
    sh.append(s); tn += 1
R = Rig()
R.add("body", None, [0, 0, 0], shape={"shape": "sphere", "size": {"r": 0.3}}, anim={"axis": "x", "deg": 4, "speed": 0.3, "phase": 0})
R.add("tentA", "body", [0, -0.08, 0], shape={"shape": "sphere", "size": {"r": 0.04}}, anim={"axis": "z", "deg": 4, "speed": 0.35, "phase": -1.0})
R.add("tentB", "body", [0, -0.08, 0], shape={"shape": "sphere", "size": {"r": 0.04}}, anim={"axis": "x", "deg": 4, "speed": 0.3, "phase": -2.0})
d = {
    "name": "man-o-war",
    "_about": ("THE PORTUGUESE MAN O' WAR, Physalia physalis (2026-12-21, code/tools/creaturegen/rework/living4/man_o_war.py, with rework/sea2/sl.py): "
               "a SIPHONOPHORE colony -- the GAS FLOAT 25 cm long, an elongated blue-violet bladder (no translucency in the engine: a pale "
               "solid, deeper below, pinker toward the top), its front end turned up into a blunt point; along its top the wavy pink-violet "
               "CREST (one membrane sail, pleated); under it knots of blue and violet POLYPS; and %d TENTACLES (sharp.js strands, `strand: "
               "true`): four 1.3-1.6 m long, the rest 0.4-0.8 m, a few short ones curled under the float, deep blue paling to the tips, "
               "swaying on two bones. A drifter at the surface (the jellyfish's `fly` plumbing). Coats: blue, violet, pale. Region: "
               "mediterranean (washed in from the Atlantic), europe (the Atlantic coasts: Portugal, Biscay, Cornwall), mesoamerica (the "
               "Caribbean and the Gulf); warm open ocean everywhere.") % tn,
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [1.2, 2.6], "speed": [0.01, 0.04], "hz": 0.4}},
    "colors": {"float": "#9cc0ea", "floatLow": "#6a8ed8", "crest": "#c48ad8", "crestLow": "#a8a4e4", "crestEdge": "#e08ac0",
               "polyp": "#4a5ac8", "polyp2": "#8a5ac0", "tent": "#3a4ab8", "tentTip": "#8a9ae0"},
    "coats": [{"name": "blue"}, {"name": "blue"},
              {"name": "violet", "float": "#b4a4e4", "floatLow": "#8a74d0", "crest": "#d88ac8", "crestEdge": "#e86aa8"},
              {"name": "pale", "float": "#c8dcf0", "floatLow": "#9ab4e0", "crest": "#d8b4e4", "tent": "#5a6ac8"}],
    "parts": scale_rig(R.parts, L),
}
write("man-o-war", L, d, sh, None, cell=0.012, tris=(6000, 1800))
l4lib.finish("creatures/sea/man-o-war", "creatures/sea/", views="side,q,top")
if "--shot" in sys.argv:       # (the float close up: the tentacles make the views tall)
    l4lib.face("creatures/sea/man-o-war", "man-o-war", 0.0, 0.035, 0.22, views="side")
