"""THE TREVI FOUNTAIN (trevi.py): its running water, as `flow` markers the game's waterworks draw (code/js/water/fountains.js) --
the pools in the three shells and what spills over their lips, the veins thrown out of clefts in the rock, the basin."""
import math
from trevi_kit import RIMP, WATER, WALK
from kit import r4

BOWLS = [((0, 5.7), 2.55, 1.9, 1.62), ((0, 6.3), 3.35, 2.3, 1.12), ((0, 6.5), 4.75, 3.75, .42)]      # the three lips: middle, half width, depth, height
VEINS = [((-9.9, 1.1, 8.6), (-10.4, 10.6), .16), ((6.6, .4, 9.2), (7.1, 11.9), .34), ((-17.6, .3, 6.6), (-17.9, 9.2), .16),   # (the cleft; where it strikes; how thick)
         ((13.2, .5, 7.4), (13.6, 10.0), .16), ((17.9, .5, 6.9), (17.8, 9.4), .16), ((-6.2, .2, 9.6), (-6.4, 12.3), .16)]
LOVERS = (19.563, 22.464, -(math.pi / 2 + .2626))                     # the lovers' little fountain: x, z, its yaw

flow = lambda at, **data: {"type": "marker", "role": "flow", "at": [[r4(v) for v in q] for q in at], "data": data}


def flows():
    out = 1.03                                                        # (the water stands over the lip and leaves it from its edge)
    lips = [(cx, y, cz, a * out, b * out) for (cx, cz), a, b, y in BOWLS]
    under = [y for _, y, _, _, _ in lips[1:]] + [WATER]
    x, z, yaw = LOVERS; c, s = math.cos(yaw), math.sin(yaw)
    return {
        "water of the basin": flow([[0, WATER, 0, 0]], kind="basin", pts=[v for q in [(-16.77, .1), *RIMP, (17.81, .1)] for v in q], run=[0, .12]),
        "falling water": flow([[x_, y + .03, z_, 0] for x_, y, z_, _, _ in lips], kind="rim", r=[r4(l[3]) for l in lips], rz=[r4(l[4]) for l in lips],
                              h=[r4(l[1] - u) for l, u in zip(lips, under)], arc=[-84, 84], out=.55),
        "water in the bowls": flow([[x_, y + .025, z_, 0] for x_, y, z_, _, _ in lips], kind="oval", r=[r4(l[3]) for l in lips], h=[r4(l[4]) for l in lips], run=[0, .6]),
        "veins from the rock": flow([[*a, math.atan2(b[0] - a[0], b[1] - a[2])] for a, b, _ in VEINS], kind="spray", r=[w for _, _, w in VEINS], h=.12, n=5, spread=.22,
                                    out=[r4(math.hypot(b[0] - a[0], b[1] - a[2])) for a, b, _ in VEINS], drop=[r4(a[1] - WATER) for a, _, _ in VEINS]),
        "crossing jets of the lovers' fountain": flow([[x + q * .32 * c + .28 * s, WALK + .95, z - q * .32 * s + .28 * c, yaw + math.atan2(-q * .5, .14)] for q in (-1, 1)],
                                                      kind="spray", r=.025, h=.02, n=2, spread=.03, out=.52, drop=.6)}
