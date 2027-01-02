"""DICKINSONIA (2027-01-01), a model of its own: nothing alive or dead has its plan -- a quilted oval mat of half-ribs, those of one side
set between those of the other. `python3 dickinsonia.py` writes assets/creatures/sea/dickinsonia.json."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import creaturefold as cf   # noqa: E402

L, W, H, N = .15, .112, .0085, 24          # half length, half width, half height, ribs a side
r = lambda v: round(v, 5)
def out(u): return W * (max(0, 1 - ((u + .06) / 1.06) ** 2) ** .5 if u < 0 else max(0, 1 - ((u + .06) / 1.06) ** 2) ** .5)   # half width at u (-1 tail .. 1 head)


shape = [{"id": "mat", "type": "ell", "c": [-.008, H * .72, 0], "r": [L, H, W], "k": .002, "color": "@body"},
         {"id": "rim", "type": "ell", "op": "paint", "c": [-.008, 0, 0], "r": [L * 1.02, .0035, W * 1.02], "kc": .002, "color": "@rim"}]
for s, side in ((1, "L"), (-1, "R")):
    for i in range(N):
        t = (i + (.5 if s < 0 else 0)) / (N - .5); u = .93 - 1.84 * t ** .92                       # the front ribs broad, the hind ones crowded and new
        a = math.radians(78 - 160 * t) * (1 if t < .5 else 1); wide = .0052 * (1 - .62 * t) + .0012
        pts = []
        for j in range(7):   # from the midline outward, fanned forward at the head and back at the tail
            q = j / 6; x0 = u * L * .9 - .004; reach = 1.0
            # the far end lies on the oval's edge, in the direction the rib fans out to
            lo, hi = 0.0, .3
            for _ in range(22):
                m = (lo + hi) / 2; x, z = x0 + math.sin(a) * m * .82, math.cos(a) * m
                inside = ((x + .008) / L) ** 2 + (z / W) ** 2 < .93; lo, hi = (m, hi) if inside else (lo, m)
            d = lo * q * reach; x, z = x0 + math.sin(a) * d * .82, math.cos(a) * d
            h = H * .72 + H * max(0, 1 - ((x + .008) / L) ** 2 - (z / W) ** 2) ** .5
            pts.append([r(x), r(h - wide * .42), r(s * max(z, .0015)), r(wide * (1 - .25 * abs(2 * q - 1)))])
        shape.append({"id": f"rib{side}{i}", "type": "tube", "pts": pts, "k": .0012, "kc": .0012, "color": "@ribB" if i % 2 else "@rib"})
shape.append({"id": "midline", "type": "tube", "op": "paint", "pts": [[r(L * .86), r(H * 1.1), 0, .0016], [0, r(H * 1.72), 0, .0022], [r(-L * .96), r(H * 1.0), 0, .001]], "kc": .001, "color": "@mid"})

cf.write(f"{cf.CREATURES}/sea/dickinsonia.json", {
    "name": "dickinsonia", "kind": "parts", "facet": False, "flags": {"print": "none"},
    "_about": "DICKINSONIA (code/tools/creaturegen/prehistoric/dickinsonia.py), Ediacaran (567-550 Ma), of the sea floors of South Australia, the White Sea, Ukraine and China: one of the oldest animals of all, long a riddle -- lichen, jelly, worm? -- until traces of cholesterol in a fossil settled it in 2018. A flat quilted oval, a few millimetres to 1.4 m long and only some millimetres thick (here 30 cm), of half-ribs set off against each other along a midline, broad at the front, new ones budding at the rear; no mouth, no gut, no limbs. It lay on the slimy mats of the floor, soaked up what was under it, and moved on, leaving its faint print behind. Its colours are not known. Variant `young`.",
    "colors": {"body": "#8a5a50", "rib": "#a87264", "ribB": "#9c6658", "rim": "#6a423c", "mid": "#5a342e"},
    "coats": [{"name": "rose brown"}, {"name": "rose brown"}, {"name": "ochre", "body": "#8a6e40", "rib": "#b0925a", "ribB": "#a2844e", "rim": "#66502e", "mid": "#544024"}, {"name": "pale violet", "body": "#6e6076", "rib": "#94849c", "ribB": "#887890", "rim": "#4e4456", "mid": "#403648"}],
    "parts": [{"id": "body", "parent": None, "shape": "sphere", "size": {"r": .03}, "pos": [0, 0, 0], "color": "@body"}],
    "variants": {"young": {"scale": .35}},
    "sculpt": {"keep": [], "mesh": {"cell": .0013, "tris": [14000, 3000]}, "shape": shape}})
