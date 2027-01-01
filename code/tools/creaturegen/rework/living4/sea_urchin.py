# THE SEA URCHIN (Paracentrotus lividus, the purple sea urchin of the Mediterranean and the Atlantic coast; 2026-12-21,
# rework/living4/sea_urchin.py), written whole with rework/sea2/sl.py (imported) at unit test diameter, scaled to 6 cm.
# What makes it a sea urchin: the TEST -- a round shell flattened top and bottom, flat on the rock -- bristling all over
# with long, straight, sharp SPINES (a ball of needles; ~3 cm, as long as half the test is wide, shorter and blunter
# under it and round the top's centre), each standing out along the shell's normal with a little scatter; between the
# spines the shell's FIVE double bands of tube feet running pole to pole (pentaradial: the starfish's symmetry rolled
# into a ball); the APICAL DISC on top (the anus in its ring of plates); underneath the MOUTH with the five white teeth
# of Aristotle's lantern. The spines are sharp.js STRANDS (`strand: true`: a few sides and segments each, near mesh;
# every third on the mid mesh too) -- 260 of them ~6k triangles. Coats: purple, olive-green, red-brown, black (Arbacia).
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sea2"))
from sl import S, Rig, tube_part, scale_rig, write, add, mul, norm   # noqa: E402
import l4lib   # noqa: E402

L = 0.06
A, B = 0.5, 0.27            # the test's half width, half height (unit diameter)
YC = B - 0.02               # its centre's height (the flat underside just in the rock)
def surf(th, ph):
    """the test's surface at polar angle th (0 the top) and azimuth ph; and its outward normal"""
    st, ct = math.sin(th), math.cos(th)
    p = [A * st * math.cos(ph), YC + B * ct, A * st * math.sin(ph)]
    n = norm([st * math.cos(ph) / A, ct / B, st * math.sin(ph) / A])
    return p, n
FR = {"o": [0, YC, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.3}
sh = [
    S("ell", id="test", c=[0, YC, 0], r=[A, B, A], k=0.02, color="@body", pat="mottle", frame=FR),
    S("ell", id="flat", c=[0, YC - B * 0.82, 0], r=[A * 0.8, B * 0.35, A * 0.8], k=0.06, color="@body"),
    S("ell", id="apical", c=[0, YC + B * 0.98, 0], r=[0.07, 0.03, 0.07], k=0.02, color="@disc"),
    S("ell", id="anus", c=[0, YC + B * 1.02, 0], r=[0.025, 0.02, 0.025], k=0.006, color="@dark", op="sub"),
    S("ell", id="mouth", c=[0, -0.01, 0], r=[0.08, 0.03, 0.08], k=0.006, color="@dark", op="paint", kc=0.01),
]
# the FIVE AMBULACRA: a pale double band of tube-foot pores down each meridian, apex to mouth
for i in range(5):
    ph = math.radians(72 * i + 18)
    for j in range(14):
        th = math.radians(14 + 152 * j / 13)
        for dd in (-0.05, 0.05):
            p, n = surf(th, ph + dd / max(0.25, math.sin(th)))
            sh.append(S("ell", id=f"amb{i}_{j}{'ab'[dd > 0]}", c=p, r=[0.018, 0.018, 0.018], k=0.002, kc=0.004, color="@feet", op="paint"))
# the SPINES: a Fibonacci spread over the test, each along the normal with a little scatter; longest round the equator
# and the upper flank, shorter on top and underneath; every third on the mid mesh too
rng = random.Random(5)
N = 340; k = 0; GA = math.pi * (3 - math.sqrt(5))
for i in range(N):
    y = 1 - 2 * (i + 0.5) / N
    th = math.acos(y); ph = GA * i
    if th > math.radians(150): continue                      # (none on the flat underside's middle: the tube feet hold it there)
    p, n = surf(th, ph)
    up = math.cos(th)
    Ls = 0.5 * (1.0 - 0.35 * max(0.0, up - 0.55) / 0.45 - 0.55 * max(0.0, -up - 0.3) / 0.6) * rng.uniform(0.85, 1.12)
    d = norm([n[0] + rng.uniform(-0.15, 0.15), n[1] + rng.uniform(-0.12, 0.12) + 0.05, n[2] + rng.uniform(-0.15, 0.15)])
    if up < -0.3: d = norm([d[0], d[1] * 0.4, d[2]])          # (the lower ones splayed out, propping it)
    r0 = 0.014 * (0.9 + 0.2 * rng.random())
    pts = [add(p, mul(n, -0.03)) + [r0 * 1.1], add(p, mul(d, 0.01)) + [r0], add(p, mul(d, Ls * 0.5)) + [r0 * 0.6], add(p, mul(d, Ls)) + [0.0]]
    s = S("horn", id=f"sp{k}", pts=[[round(v, 5) for v in q] for q in pts], color="@spine", tip="@tipc", tipAt=0.4, strand=True, n=2, sides=4)
    if k % 3 == 0: s["far"] = True
    sh.append(s); k += 1
# the LANTERN's five white teeth meeting under the mouth
for i in range(5):
    a = math.radians(72 * i)
    sh.append(S("ell", id=f"tooth{i}", c=[0.035 * math.cos(a), -0.012, 0.035 * math.sin(a)], r=[0.018, 0.012, 0.018], k=0.004, color="@tooth"))
R = Rig()
R.add("body", None, [0, 0, 0], shape={"shape": "sphere", "size": {"r": 0.5}})
d = {
    "name": "sea-urchin",
    "_about": ("THE SEA URCHIN, Paracentrotus lividus (the purple sea urchin; 2026-12-21, code/tools/creaturegen/rework/living4/sea_urchin.py, "
               "with rework/sea2/sl.py): a round TEST 6 cm across, flattened top and bottom, flat on the rock, bristling with ~%d long "
               "straight sharp SPINES (sharp.js strands, `strand: true`: a ball of needles, ~3 cm, shorter on top and splayed underneath), "
               "between them the FIVE pale double bands of tube-foot pores pole to pole (pentaradial), the APICAL DISC on top, underneath "
               "the MOUTH with the five white teeth of Aristotle's lantern. A creeper on the rock (no legs: `print: none`). Coats: purple, "
               "olive-green, red-brown, black (Arbacia lixula). Region: mediterranean (rock pools and reefs), europe (the Atlantic "
               "coast: Ireland, Brittany, Iberia).") % k,
    "kind": "parts",
    "facet": False,
    "flags": {"print": "none"},
    "colors": {"body": "#3a1e3a", "spine": "#4a2250", "tipc": "#8a5a92", "feet": "#5e3e5e", "disc": "#5a3a5a", "dark": "#140a12", "tooth": "#ece4d4"},
    "coats": [{"name": "purple"}, {"name": "purple"},
              {"name": "olive-green", "body": "#3a3a1c", "spine": "#4a4a22", "tipc": "#8a8a52", "feet": "#56562e", "disc": "#4a4a2a"},
              {"name": "red-brown", "body": "#4a2218", "spine": "#6a2a1a", "tipc": "#a8684a", "feet": "#6a4032", "disc": "#5a3226"},
              {"name": "black (Arbacia)", "body": "#141214", "spine": "#18161a", "tipc": "#2e2a30", "feet": "#2a282a", "disc": "#222022"}],
    "parts": scale_rig(R.parts, L),
}
write("sea-urchin", L, d, sh, None, cell=0.012, tris=(5000, 1600))
l4lib.finish("creatures/sea/sea-urchin", "creatures/sea/", views="side,q,top")
