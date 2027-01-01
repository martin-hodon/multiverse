"""AACHEN CATHEDRAL (2026-12-25): python3 code/tools/archgen/aachen.py -- writes assets/architecture/aachen-cathedral.json, its finish, its doors and patterns.

aachen_kit      the frame, vaults over any plan, tracery, pinnacles, OpenStreetMap's outlines      aachen_core     octagon, ambulatory, gallery, dome
aachen_west     porch, hall, stairs, tower, bridge        aachen_choir   the Gothic choir           aachen_chapels  the five chapels
aachen_furnish  chandelier, throne, altar, shrines, chairs, statues     aachen_site   squares, cloister, baptistery     aachen_paint  pictures, colours, files"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from aachen_kit import *
import aachen_chapels, aachen_choir, aachen_core, aachen_furnish, aachen_paint, aachen_site, aachen_west

Y = Yard(); W = aachen_core.build(Y); aachen_west.build(Y); aachen_choir.build(Y); aachen_chapels.build(Y); aachen_furnish.build(Y); aachen_site.build(Y); Y.flush()
tri = {n: len(d["at"]) * (len(d["faces"]) // 3 if d["type"] == "mesh" else 12) for n, d, _ in Y.parts}
import re; g = {}
for k, v in tri.items(): q = re.sub(r" \d+$", "", k); g[q] = g.get(q, 0) + v
print("triangles", sum(tri.values()), sorted(((v, k) for k, v in g.items()), reverse=True)[:int(os.environ.get('TOP', 25))])
aachen_paint.write(Y, W.doors)
