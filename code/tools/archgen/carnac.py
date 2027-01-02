#!/usr/bin/env python3
"""THE STONE ROWS OF KERLESCAN AT CARNAC (Brittany, about 4500-3300 BC): assets/architecture/carnac-kerlescan.json.

Carnac has three great fields of rows -- Le Menec (1,165 m), Kermario (1,300 m), Kerlescan (355 m). Kerlescan is built because it is whole in one view and
the best kept; the others are of the same making, only longer.
MEASURED (the published figures): 13 rows fanned out 139 m wide at the west and drawing together to the east, 355 m long, 555 stones, up to 4 m high in the
west and 80 cm in the east; at the west end an enclosure of 39 stones set close.
ESTIMATED: where each stone stands in its row (spaced wider toward the east, as there), the enclosure's outline, each stone's shape.

+x east, +z south, metres.
    python3 code/tools/archgen/carnac.py
"""
import math, random
from kit import lying_stone, r4, rough_stone
from megalith import boulder_stone, strip_plan
from monument import Site

S = Site("carnac-kerlescan", "Carnac, the Rows of Kerlescan"); A = S.D.add; R = random.Random(4500)
P = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
ROWS, RING, ALL, X0, X1, W0, W1 = 13, 39, 555, -150.0, 205.0, 139.0, 78.0
G = .05                                               # the turf

A("heath", {"type": "prism", "plan": {"points": [[-205, -62], [-196, -78], [-150, -86], [60, -66], [215, -54], [224, -20], [224, 24], [215, 56], [60, 68], [-150, 88], [-196, 80], [-205, 62]][::-1]}, "height": G, "walked": True, "railing": False, "at": [P(0, 0, 0)]},
  about="the heath the rows cross")
A("path", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in strip_plan([(-196, 74), (-150, 81), (0, 68.5), (60, 62), (140, 54.5), (212, 49)], 2.2)]}, "height": .03, "walked": True, "railing": False, "at": [P(0, G, 0)]}, about="the visitors' path along the south side")

# the heights fall from west to east; a few stones in a hundred have fallen
hs = [3.9, 3.2, 2.7, 2.3, 1.95, 1.65, 1.4, 1.15, .95, .8]; KINDS = 4
places, fallen = {}, {}
def stone(x, z, h, yaw):
    i = min(range(len(hs)), key=lambda k: abs(hs[k] - h)); k = R.randrange(KINDS)
    if R.random() < .05 and h < 2.5: fallen.setdefault(min(i, 7) // 2, []).append(P(x, G, z, yaw + R.uniform(-1, 1))); return
    places.setdefault((i, k), []).append(P(x, G, z, yaw + R.uniform(-.35, .35) + math.pi * R.randrange(2)))
n = ALL - RING; per = [n // ROWS + (1 if k < n % ROWS else 0) for k in range(ROWS)]; tall = R.sample(range(4), 4)
for k, m in enumerate(per):
    f = k / (ROWS - 1) - .5; end = X1 - 14 * abs(f) * 2 - R.uniform(0, 10); start = X0 + R.uniform(0, 6)
    for i in range(m):
        t = (i + R.uniform(-.28, .28)) / (m - 1); t = min(1, max(0, t)); x = start + (end - start) * (.62 * t + .38 * t * t)        # (closer in the west)
        q = (x - X0) / (X1 - X0); z = f * (W0 + (W1 - W0) * q) + 3.5 * math.sin(q * 3 + .4) + R.uniform(-.45, .45)
        h = (3.0 * (1 - q) ** 2.2 + .85) * R.uniform(.72, 1.22); stone(x, z, 3.9 if i == 0 and k in (3, 5, 9) else h, math.pi / 2)
# the enclosure at the west end: a barrel in plan, its flat side to the rows
ring = []
for i in range(400):
    a = 2 * math.pi * i / 400; c, s = math.cos(a), math.sin(a); e = .55
    ring.append((X0 - 24 + 13 * abs(c) ** e * (1 if c > 0 else -1) * (1.0 if c > 0 else 1.25), 43 * abs(s) ** e * (1 if s > 0 else -1)))
L = [0.0]
for a, b in zip(ring, ring[1:] + ring[:1]): L.append(L[-1] + math.dist(a, b))
gaps = 5; step = L[-1] / (RING + gaps); j = 0; skip = {6, 7, 8, 27, 28}                                     # (open toward the rows, and a gap in the west)
for i in range(RING + gaps):
    if i in skip: continue
    while L[j + 1] < step * i: j += 1
    (x0, z0), (x1, z1) = ring[j % 400], ring[(j + 1) % 400]; stone(x0, z0, R.uniform(1.4, 2.6), math.atan2(-(z1 - z0), x1 - x0))

count = 0
for (i, k), at in sorted(places.items()):
    h = hs[i]; w = (.5 + .36 * h) * (1.0, 1.25, .85, 1.1)[k]; t = w * (.62, .5, .8, .7)[k]; f = boulder_stone if k != 1 else rough_stone; count += len(at)
    A(f"stones {i + 1}{'abcd'[k]}", {**f(w, t, h, seed=i * 10 + k, sink=.25, rough=.12, sides=9), "at": at}, about="THE ROWS: more than five hundred granite boulders, set on end and left as they were found, shoulder high and more in the west, knee high in the east" if count == len(at) else None)
for i, at in sorted(fallen.items()):
    h = hs[i * 2 + 1]; count += len(at); A(f"fallen stones {i + 1}", {**lying_stone(h, h * .45, h * .32, seed=i, sink=.08, sides=9), "at": at}, about="the fallen ones" if not i else None)
assert count == ALL, count

GRAN = ["#a3a096", "#8c897f", "#b9b6ab", "#646158"]
S.write("THE ROWS OF KERLESCAN AT CARNAC (Brittany, between about 4500 and 3300 BC): 555 standing stones, 13 rows running 355 metres across the heath, fanned out at the west before an enclosure of 39 stones and drawing together to the east, man-high boulders sinking to knee-high ones. "
        "The smallest and best kept of Carnac's three great fields, some three thousand stones in all, the greatest gathering of them in the world. What they were for nobody knows: the legend says a Roman legion turned to stone. Each stone's place in its row is estimated. (code/tools/archgen/carnac.py)",
        [{"parts": ["heath"], "pattern": "materials/grass", "palette": "lawn"}, {"parts": ["path"], "pattern": "stone/sand", "palette": "gravel"}, {"pattern": "stone/bare granite", "palette": GRAN, "moss": True}],
        {"color": "#8f8c83", "accent": "#7a776e", "pat": "granite"}, era="-4500 - -3300", region="France", facts={"stones": {"value": ALL, "src": "Wikipedia"}, "length": {"value": 355, "src": "Wikipedia"}})
