# THE THEODOSIAN WALLS: 196 m of the land walls of Constantinople, whole as about AD 450, to be walked from the field to the city (2027-01-01):
#     python3 code/tools/archgen/theodosian.py   ->   assets/architecture/theodosian-walls.json, its finish and its doors
# PUBLISHED (Wikipedia, after Meyer-Plath and Schneider, and Turnbull): the inner wall 4.5 to 6 m thick and 12 m high, small limestone blocks round a core of mortar, tied by seven to eleven bands of brick 40 cm
# thick; its towers 15 to 20 m high and 10 to 12 m wide, some 55 m apart, square or eight-sided; the terrace between the walls 15 to 20 m wide; the outer wall 2 m thick and 8.5 to 9 m high, its towers 12 to
# 14 m, each opposite a gap between two of the inner; the outer terrace some 20 m; the moat over 20 m wide and up to 10 m deep, walls across it, a battlement of 1.5 m along its edge.
# ESTIMATED: the two terraces' levels, the towers' rooms, the stairs, the gate (one of the lesser gates between two towers, such as the Gate of the Spring; its passage 5 m), the moat here 7 m deep and dry.
# NOT BUILT: the vaulted chambers in the outer wall's back, the city. THE FRAME: +z the field (the west), x along the wall.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from castlekit import Keep
from curtain import Curtain, Works
from kit import at, index_add, r4, write_json
from meshkit import Mesh, Solid
from monument import Site, add_patterns, box

G, TERRACE, BED, END = .1, 2.5, -7.0, 98.0            # the field's level, the two terraces' and the moat's, half the stretch
SCARP, COUNTER, WAY = 39.0, 60.0, 4.0                 # the moat's two edges, half the causeway's width
S = Site("theodosian-walls", "Theodosian Walls"); D = S.D; A = D.add; W = Works(D)
line = lambda z: [(END, z), (-END, z)]

inner = Curtain(W, "inner wall", line(0), closed=False, T=5.0, H=10.5, ground=TERRACE, sink=3.5, tp=.8, breast=1.0, merlon=1.1, step=2.8, crenel=1.0, storeyH=5.2, about="THE INNER WALL, the great one: 5 m thick, 12 m high")
T = dict(over=6.2, roof="deck", stair=True, w=1.7)
for x, kind in ((-69, "round"), (-13.2, "square"), (13.2, "square"), (69, "round")):
    shape = dict(kind="square", size=(10.8, 8.2)) if kind == "square" else dict(kind="round", R=6.0, sides=8, e=5.0)
    inner.tower(f"inner tower {['far south', 'south', 'north', 'far north'][(x > -50) + (x > 0) + (x > 50)]}", (x, 0), **shape, **T, about={-69: "one of the EIGHT-SIDED TOWERS, 20 m high", -13.2: "the SQUARE TOWERS either side of the gate"}.get(x))
inner.gate("inner gate", (0, 0), width=5.0, height=5.6, length=11.0, about="THE GATE: its vaulted passage through the great wall")
outer = Curtain(W, "outer wall", line(21.0), closed=False, T=2.4, H=3.9, ground=TERRACE, sink=4.0, tp=.6, breast=.9, merlon=1.0, step=2.2, crenel=.8, storeyH=3.9, about="THE OUTER WALL, 2 m thick, 8.5 m high from the field")
for i, x in enumerate((-82, -41, -9.5, 9.5, 41, 82)):
    outer.tower(f"outer tower {i + 1}", (x, 21.0), kind="square", size=(6.4, 4.0), back=1.6, w=.9, over=4.0, roof="deck", stair=True, newel=1.15, low=-1.0, about="the OUTER TOWERS, each before a gap between two of the inner ones" if not i else None)
outer.gate("outer gate", (0, 21.0), width=4.0, height=3.2, length=8.0, about="the outer gate, in line with the inner")
for c, xs in ((inner, ((-42, 1), (42, -1))), (outer, ((-60, 1), (26, 1)))):
    for x, way in xs: c.flight((x, 0 if c is inner else 21.0), way=way, width=1.8)
W.flush()
Keep(D, lambda *p: p).crenels([t.removesuffix(" parapet") for t in list(D.parts) if t.endswith(" parapet") and " tower " in t], 2.3)

# the ground between: the terraces, the moat and its edges
def slope_box(x0, x1, z0, y0, z1, y1, foot):
    """ground falling evenly from z0 at y0 to z1 at y1"""
    return Mesh().rings([[(x, foot, z0), (x, y0, z0), (x, y1, z1), (x, foot, z1)] for x in (x0, x1)]).part(walked=True)
block = lambda x0, x1, z0, z1, y0, y1, **kw: box(x1 - x0, z1 - z0, y1 - y0, [at((x0 + x1) / 2, y0, (z0 + z1) / 2)], **kw)
A("city ground", block(-END, END, -19, -2.4, -.5, TERRACE, walked=True), about="the city's edge: the walls' own military road")
A("city bank", slope_box(-END, END, -19, TERRACE, -33, 0, -.5))
A("inner terrace", block(-END, END, 2.4, 19.9, -.5, TERRACE, walked=True), about="THE INNER TERRACE (the peribolos), where the defenders stood")
A("gate floors", Mesh().box(0, 0, 5.2, 5.2, TERRACE - .4, TERRACE + .02).box(0, 21, 4.2, 2.6, TERRACE - .4, TERRACE + .02).part(walked=True))
A("outer terrace", block(-END, END, 22.1, SCARP - 1.2, -.5, G, walked=True), about="THE OUTER TERRACE (the parateichion), open to every arrow from two walls")
A("outer ramp", slope_box(-3.2, 3.2, 22.15, TERRACE, 33.5, G - .05, -.4), about="the way up to the outer gate")
A("field", block(-END, END, COUNTER + 1.0, COUNTER + 13, -.5, G, walked=True), about="the field")
A("moat bed", block(-END, END, SCARP - .2, COUNTER + .2, BED - .6, BED, walked=True), about="THE MOAT, 21 m wide, 7 m deep")
M = Solid()
for z0, z1 in ((SCARP - 1.2, SCARP), (COUNTER, COUNTER + 1.0)): M.add(-END, END, z0, z1, BED - .6, G + .02)
for s in (-1, 1): M.add(s * (END - 1), s * END, SCARP, COUNTER, BED - .6, G + .02)
A("moat walls", M.part(walked=True), about="its walls of stone")
A("causeway", block(-WAY, WAY, SCARP, COUNTER, BED - .6, G + .04, walked=True), about="the causeway to the gate, where a timber bridge could be broken off")
A("causeway parapets", box(.5, COUNTER - SCARP + 2.2, .95, [at(s * (WAY - .25), G, (SCARP + COUNTER) / 2 - .1) for s in (-1, 1)]))
A("moat cross walls", Mesh().rings([[(a, BED - .1, z), (-a, BED - .1, z), (-b, -2.2, z), (0, -1.5, z), (b, -2.2, z)] for z in (SCARP - .1, COUNTER + .1) for a, b in ((1.3, .7),)]).part(at=[at(x, 0, 0) for x in (-70, -34, 34, 70)]), about="the walls across the moat, sharp on top so that nobody ran along them; some carried the city's water pipes")
xs = [(WAY, END), (-END, -WAY)]; M = Mesh()
for a, b in xs:
    M.box((a + b) / 2, SCARP - .8, b - a, .6, G - .1, G + .9); n = round((b - a) / 2.0)
    for i in range(n): M.box(a + (b - a) * (i + .5) / n, SCARP - .8, 1.25, .6, G + .9, G + 1.5)
A("moat battlement", M.part(), about="the third line: a battlement a man's height along the moat")
D.first(["city ground", "city bank", "inner terrace", "outer terrace", "field", "moat bed", "moat walls"])

STONE = ["#c9bfa8", "#b5a98f", "#9d9178", "#a9502f", "#bb6541", "#d6cdb9"]; rows = [-.9 + .22 * (k + .5) for k in range(10)]; course = [-1.3 + .08 * (k + .5) for k in range(5)]
add_patterns("stone", {"theodosian bands": {"size": [2.4, 2.6], "res": 1024, "palette": STONE, "ground": 5, "_about": "the land walls of Constantinople: ten courses of small squared limestone blocks, then five of flat red brick in thick mortar, through the whole wall",
    "layers": [{"shape": "rect", "w": .385, "h": .2, "fill": k % 3 and 0 or 1, "vary": .12, "at": [[r4(-1.0 + .4 * i + .2 * (k % 2)), r4(y)] for i in range(6)]} for k, y in enumerate(rows)]
            + [{"shape": "rect", "w": .36, "h": .048, "fill": 3 + k % 2, "vary": .12, "at": [[r4(-1.0 + .4 * i + .2 * (k % 2)), r4(y)] for i in range(6)]} for k, y in enumerate(course)]
            + [{"field": "cloud", "colors": [2, 1], "freq": 1.5, "amount": 1.2, "alpha": .28}]}})
turf = ["city ground", "city bank", "inner terrace", "outer terrace", "field"]
S.write("THE THEODOSIAN WALLS of Constantinople (AD 404-413, the outer wall and the moat c. 447): 196 m of the six and a half kilometres that no army broke through until the cannon of 1453. +z the field. From there: THE MOAT, 21 m wide, a battlement along it; the OUTER TERRACE; the OUTER WALL with its small towers; the INNER TERRACE; and the INNER WALL, 5 m thick and 12 m high, its towers 20 m, square and eight-sided, limestone banded with red brick. One gate through both, a causeway before it, stairs up to both walls' walks, which run through the towers. ESTIMATED: the terraces' levels, the towers' rooms, the stairs, the gate. NOT BUILT: the chambers in the outer wall's back, the city.",
        [{"parts": turf, "surface": "wall", "pattern": "stone/theodosian bands"}, {"parts": turf, "pattern": "materials/grass", "palette": "epidaurus-scrub", "scale": 1.3},
         {"parts": ["moat bed"], "pattern": "materials/grass", "palette": ["#7d7a4c", "#6a6a40", "#8f8a58", "#565a34"], "scale": 1.3},
         {"parts": ["gate floors", "causeway", "outer ramp"], "surface": "floor", "pattern": "floors/flagstones", "palette": "limestone"},
         {"surface": "floor", "pattern": "floors/flagstones", "palette": "limestone", "scale": .8}, {"pattern": "stone/theodosian bands"}],
        {"color": STONE[0], "accent": STONE[3], "pat": "ashlar"}, era="413-today", region="Byzantium", site={"dig": [[-END, SCARP, -WAY, COUNTER], [WAY, SCARP, END, COUNTER]], "_dig": "the moat, either side of the causeway"},
        facts={"inner wall": {"value": 12, "src": "Wikipedia, its height"}, "towers": {"value": 20, "src": "Wikipedia, the tallest"}})
write_json("assets/doors/theodosian-walls.json", {"name": "Theodosian Walls: doors", "building": "theodosian-walls", "_about": "the gates' two leaves, oak plated with iron", "doors": [{"at": [0, TERRACE + .02, z, 0], "w": w, "h": h, "spring": r4(h - w / 2), "head": {"profile": "semicircular"}, "style": "tower", "leaves": 2} for z, w, h in ((-1.0, 5.0, 5.58), (21.0, 4.0, 3.18))]}, indent=2)
index_add(("Doors", "doors/theodosian-walls"))
