# MOON JELLY (Aurelia aurita), the bell 25 cm across -- and, as a coat, the COMPASS JELLYFISH (Chrysaora hysoscella).
# What makes a moon jelly: a broad, low SAUCER of a bell, clear and faintly blue (the engine draws no translucency --
# the bell is a pale tinted solid, lighter round its rim), FOUR violet HORSESHOE gonads showing through its top round
# the centre, fine radial canals, the margin cut into eight shallow lobes by the sense organs (rhopalia), a FRINGE of
# many short fine tentacles all round the rim, and four frilly ORAL ARMS hanging from the middle underneath. The
# compass jellyfish (params `compass`): a cream bell with SIXTEEN brown V-MARKS radiating from a brown spot on top, a
# brown-edged margin, 24 long trailing tentacles instead of the fringe, longer oral arms.
# Authored at unit diameter (y up), scaled by L.
import math
from sl import *

L = 0.25
DOME = lambda r: 0.02 + 0.14 * math.sqrt(max(0.0, 1 - (r / 0.5) ** 2))      # (the bell's top surface at radius r)
def P(r, a, y):
    return [r * math.cos(math.radians(a)), y, r * math.sin(math.radians(a))]
FR = {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.2}
sh = [
    # the BELL: a low dome, hollowed underneath into a shallow bowl; its jelly thick in the middle, thin at the rim
    S("ell", id="bell", c=[0, 0.02, 0], r=[0.5, 0.14, 0.5], k=0.01, color="@bell"),
    S("ell", id="hollow", c=[0, -0.045, 0], r=[0.46, 0.13, 0.46], k=0.012, color="@under", op="sub"),
    # the stomach's cross under the middle, and the mouth's stalk (the manubrium) the oral arms hang from
    S("ell", id="manubrium", c=[0, -0.03, 0], r=[0.07, 0.06, 0.07], k=0.02, color="@arm"),
    # the paler margin (paint), the bell's middle a shade deeper
    S("ell", id="margin", c=[0, -0.02, 0], r=[0.56, 0.07, 0.56], k=0.001, kc=0.03, color="@rim", op="paint"),
]
# the margin's eight shallow notches with a sense organ (rhopalium) in each
for i in range(8):
    a = 22.5 + 45 * i
    if math.sin(math.radians(a)) < -1e-6: continue
    sh.append(S("ell", id=f"notch{i}", c=P(0.475, a, -0.03), r=[0.02, 0.03, 0.02], k=0.006, color="@bell", op="sub", mirror=True))
    sh.append(S("ell", id=f"rhop{i}", c=P(0.452, a, -0.022), r=[0.009, 0.009, 0.009], k=0.003, color="@sense", mirror=True))
# --- the MOON JELLY's marks: the four violet HORSESHOES round the centre (each three soft paint ovals on an arc, open
# toward the middle), the radial canals (fine lines out to the rim)
for g, a0 in enumerate((45, 135)):
    gc = P(0.19, a0, 0)                                   # (the horseshoe's own centre; it opens toward the bell's middle)
    for j, da in enumerate(range(-130, 131, 26)):
        b = math.radians(a0 + 180 + da)
        q = [gc[0] + 0.075 * math.cos(b), 0, gc[2] + 0.075 * math.sin(b)]
        rr = math.hypot(q[0], q[2]); q[1] = DOME(rr)
        sh.append(S("ell", id=f"gonad{g}_{j}", c=q, r=[0.026, 0.05, 0.026], k=0.001, kc=0.014, color="@gonad", op="paint", when="moon", mirror=True))
for i in range(8):
    a = 22.5 * i
    if a > 180: break
    c = P(0.33, a, DOME(0.33))
    sh.append(S("ell", id=f"canal{i}", c=c, r=[0.12, 0.06, 0.007], rot=[0, -a, 0], k=0.001, kc=0.012, color="@canal", op="paint", when="moon", mirror=True if 0 < a < 180 else None))
# --- the COMPASS's marks: the brown spot on top, SIXTEEN V-MARKS radiating from it (two thin strokes each, the point
# toward the middle), the brown-edged margin
sh.append(S("ell", id="cspot", c=[0, 0.2, 0], r=[0.06, 0.06, 0.06], k=0.001, kc=0.01, color="@vmark", op="paint", when="compass"))
for i in range(16):
    a = 11.25 + 22.5 * i
    if math.sin(math.radians(a)) < 0: continue
    for side in (-1, 1):
        a2 = a + side * 7
        r0, r1 = 0.09, 0.4
        p0, p1 = P(r0, a, DOME(r0)), P(r1, a2, DOME(r1))
        c = mul(add(p0, p1), 0.5); c[1] = DOME(0.245)
        dd = sub(p1, p0)
        sh.append(S("ell", id=f"v{i}{'ab'[side > 0]}", c=c, r=[math.dist(p0, p1) / 2, 0.08, 0.017], rot=[0, round(math.degrees(math.atan2(-dd[2], dd[0])), 3), 0],
                    k=0.001, kc=0.014, color="@vmark", op="paint", when="compass", mirror=True))
sh.append(S("ell", id="crim", c=[0, -0.015, 0], r=[0.6, 0.045, 0.6], k=0.001, kc=0.02, color="@vmark", op="paint", when="compass"))

# the FOUR ORAL ARMS: frilly curtains hanging from the manubrium, each one membrane in its own vertical plane, a
# thicker crumpled core down its inner edge
def curtain(a, n, long):
    s = 1.0 if not long else 1.6
    outline = [(0.03, -0.04), (0.1, -0.05), (0.125, -0.1), (0.09, -0.13), (0.13, -0.18), (0.085, -0.22), (0.12, -0.27), (0.07, -0.31),
               (0.085, -0.36), (0.035, -0.4), (0.005, -0.33), (0.02, -0.22), (0.0, -0.12)]
    pts = [P(u * (1 + 0.15 * (s - 1)), a, -0.04 + (y + 0.04) * s) for u, y in outline]
    out = F(pts, "@arm", f"oral{n}", bone="armA" if n == 0 else "armB", mirror=True, smooth=1, r=0.006, rays=False)
    core = [P(0.015, a, -0.05), P(0.03, a, -0.04 - 0.12 * s), P(0.03, a, -0.04 - 0.25 * s), P(0.025, a, -0.04 - 0.34 * s)]
    out.append(S("tube", id=f"oralcore{n}", bone="armA" if n == 0 else "armB", pts=[q + [r] for q, r in zip(core, (0.022, 0.016, 0.012, 0.007))], k=0.008, color="@arm", mirror=True))
    for o in out:
        o["when"] = "compass" if long else "moon"
        o["id"] = o["id"] + ("c" if long else "")
    return out
for long in (False, True):
    sh += curtain(45, 0, long) + curtain(135, 1, long)
# the MOON JELLY's FRINGE: many short fine tentacles all round the rim (horns, hanging and drifting out a little)
n = 0
for i in range(96):
    a = 1.875 + 3.75 * i
    if math.sin(math.radians(a)) < 0: continue
    ln = 0.12 + 0.08 * ((i * 7) % 5) / 4
    p0 = P(0.458, a, -0.026)
    sh.append(S("horn", id=f"fringe{n}", bone="fringe", pts=[p0 + [0.0026], P(0.48, a + 1.0, -0.03 - ln * 0.5) + [0.002], P(0.475, a + 2.5, -0.03 - ln) + [0]],
                color="@tent", when="moon", mirror=True))
    n += 1
# the COMPASS's 24 LONG TENTACLES: in eight groups of three, between the lobes, trailing long and wavy
n = 0
for g in range(8):
    for j in (-1, 0, 1):
        a = 45 * g + 22.5 + j * 9
        if math.sin(math.radians(a)) < 0: continue
        pts, y = [], -0.04
        for k in range(6):
            rr = 0.46 + 0.02 * k + 0.012 * math.sin(k * 1.7 + g)
            pts.append(P(rr, a + 4 * math.sin(k * 1.3 + j), y) + [0.004 * (1 - k / 6) + 0.0012 if k < 5 else 0])
            y -= 0.17
        sh.append(S("horn", id=f"tent{n}", bone="fringe", pts=pts, color="@tent", when="compass", mirror=True))
        n += 1

R = Rig()
R.add("body", None, [0, 0, 0], shape={"shape": "sphere", "size": {"r": 0.35}}, anim={"axis": "x", "deg": 2, "speed": 0.35, "phase": 0})
R.add("fringe", "body", [0, -0.04, 0], shape={"shape": "sphere", "size": {"r": 0.05}}, anim={"axis": "z", "deg": 3, "speed": 0.7, "phase": -0.6})
R.add("armA", "body", [0, -0.04, 0], shape={"shape": "sphere", "size": {"r": 0.04}}, anim={"axis": "z", "deg": 6, "speed": 0.5, "phase": -1.0})
R.add("armB", "body", [0, -0.04, 0], shape={"shape": "sphere", "size": {"r": 0.04}}, anim={"axis": "x", "deg": 6, "speed": 0.5, "phase": -2.0})
d = {
    "name": "jellyfish",
    "_about": "SCULPTED (2026-12-19, code/tools/creaturegen/rework/sea2/jellyfish.py): a MOON JELLY (Aurelia aurita), the bell 25 cm across -- a broad low "
              "SAUCER of a bell hollowed underneath, its margin cut into eight shallow lobes by the sense organs (rhopalia); FOUR violet HORSESHOE gonads "
              "round the centre on top and fine radial canals (paint); a FRINGE of short fine tentacles (`horn`s) all round the rim; four frilly ORAL ARMS "
              "(one membrane curtain each, a crumpled core down its inner edge) hanging from the manubrium. The engine has no translucency for bodies: the "
              "bell is a pale blue-white solid, paler at its rim. The COMPASS JELLYFISH (Chrysaora hysoscella) is a coat (params `compass`): a cream bell "
              "with SIXTEEN brown V-MARKS radiating from a brown spot on top, a brown margin, 24 LONG trailing tentacles in eight groups of three in place "
              "of the fringe, longer oral arms. A drifting SWIMMER (the fish's plumbing: `fly`), the arms and tentacles swaying on their own bones.",
    "kind": "parts",
    "facet": False,
    "flags": {"fly": {"alt": [0.6, 2.5], "speed": [0.02, 0.08], "hz": 0.7}},
    "params": {"moon": True, "compass": False},
    "colors": {"bell": "#b8c8dc", "rim": "#e6eef6", "under": "#b8c8dc", "gonad": "#9a7ac4", "canal": "#a8b4d0", "sense": "#8a9ab8",
               "arm": "#d4cce6", "tent": "#e8ecf4", "vmark": "#7a4a2a"},
    "coats": [{"name": "moon jelly"}, {"name": "moon jelly (pink gonads)", "gonad": "#d888a8", "canal": "#c8a8c0"},
              {"name": "moon jelly (orange gonads)", "gonad": "#d89a5a", "canal": "#c8b098", "bell": "#d6d6d8"},
              {"name": "compass jellyfish", "params": {"moon": False, "compass": True}, "bell": "#e6d8b8", "rim": "#ece2c8", "under": "#d8c8a4", "arm": "#e0c8a0",
               "tent": "#c89a70", "sense": "#7a4a2a"}],
    "parts": scale_rig(R.parts, L),
}
write("jellyfish", L, d, sh, None, cell=0.006, tris=(5200, 1600))
