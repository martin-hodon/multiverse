"""mughal.py -- WHAT STANDS ROUND A MUGHAL TOMB (2026-12-31), shared by eastern_domes.py and taj_mahal.py: the garden in four parts with its
channels and cypresses, the wall round it with gatehouses, the three-domed mosque of the Taj's terrace. `A(name, part, about=)` adds a part."""
import math
from kit import r4, at
from monument import box
Q = math.pi / 2; PT = {"profile": "pointed", "spread": .5}
o = lambda q, w, s, p, head=PT, glass=False: {"at": r4(q), "width": w, "sill": s, "springing": p, "head": head, "glass": glass}
CAR = {"pattern": "stone/marble", "palette": "carrara"}
RED = ["#a4553f", "#944836", "#b3644c", "#74372a"]


def garden(A, G, lanes, w=5.0, cy=(), inner=0):
    """a Mughal garden's lawn, its paths with a channel down the middle, and cypresses"""
    A("ground", {**box(*G, .4, [at(0, -.4, 0)]), "walked": True}, about="the garden in four parts")
    for i, (x, z, l, yaw) in enumerate(lanes): A(f"path {i + 1}", {**box(l, w, .12, [at(x, 0, z, yaw)]), "walked": True}); A(f"water {i + 1}", box(l - .4, 1.3, .14, [at(x, 0, z, yaw)]))
    if cy: A("cypresses", {"type": "marker", "role": "plant", "at": [at(x, 0, z, k * 2.4 % 6.28) for k, (x, z) in enumerate(cy)], "data": {"kind": "tree", "species": "cypress", "height": 7, "seed": [1 + k % 5 for k in range(len(cy))] if len(cy) > 1 else 3}}, about="cypresses")
def walled(A, GX, GZ, gates, h=4.2, t=.9, about="THE GARDEN'S WALL", c=(0, 0), sides=(0, Q, math.pi, -Q)):
    """the wall round a garden of GX by GZ and its gatehouses: `gates` [(yaw of the side, across, deep, high, about)], each standing out past the wall, an arch through it, a kiosk on every corner; `c` the garden's middle, `sides` those that have a wall"""
    turn = lambda a, b, y=0, yaw=0: at(c[0] + a * math.cos(yaw) + b * math.sin(yaw), y, c[1] - a * math.sin(yaw) + b * math.cos(yaw), yaw); wide = {g[0]: g[1] for g in gates}; W = {}
    for yaw in sides:
        L, d = (GX, GZ / 2) if yaw in (0, math.pi) else (GZ, GX / 2); g = wide.get(yaw, 0); l = r4((L - g) / 2 if g else L)
        W.setdefault(l, []).extend([turn(s * (L - l) / 2, d - t / 2, 0, yaw) for s in ((-1, 1) if g else (0,))])
    for i, (l, pl) in enumerate(W.items()): A(f"garden wall {i + 1}", box(l, t, h, pl), about=about if not i else None); A(f"garden wall coping {i + 1}", box(l, t + .3, .3, [[*q[:1], h, *q[2:]] for q in pl]))
    for i, (yaw, w, dp, H, ab) in enumerate(gates):
        nm = f"garden gate {i + 1}"; d = (GZ if yaw in (0, math.pi) else GX) / 2 + dp / 2 - t; aw = r4(w * .34); sp = r4(H * .72 - aw * .75); side = [o(s * w * .335, w * .13, 0, H * .3) for s in (-1, 1)]
        A(f"{nm} ground", {**box(w + 6, dp + 5, .4, [turn(0, d + 2.4, -.4, yaw)]), "walked": True})
        A(nm, {"type": "enclosure", "plan": {"rect": [w, dp]}, "thickness": 1.6, "height": H, "openings": [], "glass": False, "faces": {f: [o(0, aw, 0, sp), *side] for f in "02"}, "at": [turn(0, d, 0, yaw)]}, about=ab)
        A(f"{nm} niches", {"type": "wall", "width": r4(w * .22), "height": r4(H * .36), "thickness": .25, "openings": [o(w * .11, w * .13, .4, H * .33 - w * .11)], "at": [turn(s * w * .335, d + e * (dp / 2 + .12) + .125, H * .56, yaw) for s in (-1, 1) for e in (-1, 1)]})
        A(f"{nm} frame", {"type": "wall", "width": r4(aw + 1.8), "height": r4(H + .9), "thickness": .3, "openings": [o((aw + 1.8) / 2, aw, 0, sp)], "at": [turn(0, d + dp / 2 + .3, 0, yaw)]}); A(f"{nm} roof", {**box(w, dp, .45, [turn(0, d, H - .02, yaw)]), "flatRoof": True})
        A(f"{nm} merlons", {"type": "enclosure", "plan": {"rect": [w, dp]}, "thickness": .35, "height": .9, "openings": [], "at": [turn(0, d, H + .4, yaw)]}); A(f"{nm} kiosks", {"type": "component", "use": "components/chhatri", "params": {"n": 6, "r": r4(w * .06), "colH": r4(w * .09)}, "at": [turn(a * w * .42, d + b * (dp / 2 - w * .08), H + .42, yaw) for a in (-1, 1) for b in (-1, 1)]})
WALLED = [f"garden gate {i} {k}" for i in range(1, 5) for k in ("frame", "kiosks")]
GRASS = [{"parts": ["ground"], "pattern": "materials/grass", "palette": "andes-slope"}, {"parts": ["water 1", "water 2", "water 3", "water 4"], "color": "#5f8c8a", "accent": "#4a7472", "pat": "plain"}, {"parts": ["cypresses"], "color": "#4c6b3a", "accent": "#37512a", "pat": "plaster"}]


def mosque3(A, nm, x, z, yaw, about=None):
    """a hall of red sandstone 57 by 23.5 m under three marble domes, a tall arch in the middle of its front, one either side, an eight-sided tower on every corner; its front along its own +z"""
    turn = lambda a, b, y=0: at(x + a * math.cos(yaw) + b * math.sin(yaw), y, z - a * math.sin(yaw) + b * math.cos(yaw), yaw); W, D, H, PW, PH = 56.6, 23.4, 13.4, 17.0, 19.5
    A(nm, {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": 2.2, "height": H, "interior": True, "glass": False, "openings": [], "faces": {"0": [o(0, 9.4, 0, 5.4), *(o(s * 18.0, 7.6, 0, 5.0) for s in (-1, 1))]}, "at": [turn(0, 0)]}, about=about)
    A(f"{nm} portal", {"type": "wall", "width": PW, "height": PH, "thickness": 1.6, "openings": [o(PW / 2, 10.4, 0, 8.6)], "at": [turn(0, D / 2 + 1.6)]}); A(f"{nm} portal frame", {"type": "wall", "width": 13.4, "height": PH - 1.6, "thickness": .2, "openings": [o(6.7, 11.0, 0, 8.8)], "at": [turn(0, D / 2 + 1.78)]})
    A(f"{nm} cross walls", {"type": "wall", "width": D - 4.2, "height": H - .1, "thickness": 1.8, "openings": [o((D - 4.2) / 2, 7.0, 0, 5.4)], "at": [[*turn(s * 9.6 + .9, 0)[:3], r4(yaw + Q)] for s in (-1, 1)]})
    A(f"{nm} roof", {**box(W, D, .6, [turn(0, 0, H - .02)]), "flatRoof": True}); A(f"{nm} merlons", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": .4, "height": 1.1, "openings": [], "at": [turn(0, 0, H + .56)]})
    for k, (a, R, hd) in enumerate(((0, 5.4, 4.6), (-18.0, 4.3, 3.0), (18.0, 4.3, 3.0))):
        A(f"{nm} drum {k + 1}", {"type": "column", "radius": R, "height": hd, "sides": 24, "at": [turn(a, -1.0, H + .5)]}); A(f"{nm} dome {k + 1}", {"type": "dome", "radius": R, "thickness": 0, "sides": 24, "head": {"profile": "onion", "bulge": 1.12, "neck": .34}, "at": [turn(a, -1.0, H + .5 + hd)]})
    A(f"{nm} towers", {"type": "prism", "plan": {"sides": 8, "radius": 2.0}, "height": H + 3.2, "flatRoof": True, "at": [turn(s * (W / 2), e * (D / 2)) for s in (-1, 1) for e in (-1, 1)]}); A(f"{nm} kiosks", {"type": "component", "use": "components/chhatri", "params": {"n": 8, "r": 1.7, "colH": 2.4}, "at": [turn(s * (W / 2), e * (D / 2), H + 3.18) for s in (-1, 1) for e in (-1, 1)]})
