#!/usr/bin/env python3
"""THREE HENGES OF BRITAIN, as they stood when they were whole, about 2500 BC: assets/architecture/{avebury,ring-of-brodgar,stones-of-stenness}.json.

AVEBURY. MEASURED (OpenStreetMap, osm/avebury.json; (c) OpenStreetMap contributors, ODbL 1.0): the places of the 40 stones and markers known of the outer ring, which is no true circle (161 to 178 m from
its middle), of the Cove, of the northern and southern inner rings and the obelisk. WELL KNOWN: some 98 stones in the outer ring, 27 and 29 in the inner ones; the ditch some 21 m wide and 9 to 10 m deep with a flat floor, cut in the
chalk with antler picks; the bank some 6 m high over a narrow berm; four ways in. ESTIMATED: the eastern half's stones, filled in at the spacing of the western, and the stones' single shapes.
RING OF BRODGAR. WELL KNOWN: 104 m across, 60 stones once (27 stand), up to 4.7 m high, thin slabs of flagstone; a ditch cut 3 m deep and 9 m wide in the rock, no bank; two causeways, north-west and south-east.
STONES OF STENNESS. MEASURED (osm/stenness.json, the same credit): the places of eight stones and of the hearth. WELL KNOWN: twelve stones in a ring of some 32 m, up to 5.7 m high and a hand's breadth or two thick; ditch and bank round
them, one way in, a square hearth in the middle. ESTIMATED: the other four places, the ditch's and the bank's sections.
NOT BUILT: the village in Avebury and its roads, the avenues beyond their first stones, the Comet Stone and the Watch Stone.

North is -z.
    python3 code/tools/archgen/henges.py [avebury brodgar stenness]
"""
import math, random, sys
from castlekit import Keep
from kit import Doc, r4, rough_stone
from megalith import bearing_pt
from meshkit import Mesh

CREDIT = "Places (c) OpenStreetMap contributors, ODbL 1.0. "
rad = math.radians; sm = lambda t: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, t)))
bear = lambda x, z: math.degrees(math.atan2(x, -z)) % 360
turn = lambda a, b: abs((a - b + 180) % 360 - 180)


class Henge:
    """ground on a polar net round the middle: `lip(b)` the ditch's inner edge at bearing b, `section` [(metres out from it, height)], the ways in `gaps` [(bearing, half width in metres)]"""
    def __init__(self, lip, section, gaps, step=3.0, edge=6.0):
        self.D = Doc(); self.K = Keep(self.D); self.lip, self.gaps, self.edge = lip, gaps, edge; self.R = max(lip(b) for b in range(0, 360, 5)) + section[-1][0]
        mid = self.R - section[-1][0] / 2; g = [b + s * math.degrees(w / mid) for b, hw in gaps for s in (-1, 1) for w in (hw, hw + edge / 2, hw + edge)]
        self.B = sorted({r4(b % 360) for b in g} | {r4(b) for b in (step * k for k in range(round(360 / step))) if all(turn(b, c) > step * .3 for c in g)}); self.mid = mid; self.section = section
    def y(self, b, h):
        """the section's height h at bearing b: level where a way goes in"""
        for c, hw in self.gaps: h *= sm((rad(turn(b, c)) * self.mid - hw) / self.edge)
        return h + .06
    def band(self, name, u0, u1, role, about=None, **kw):
        """the ground between two places of the section, all round"""
        rows = [(u, h) for u, h in self.section if u0 <= u <= u1]; V, F = [], []; n, m = len(self.B), len(rows)
        for b in self.B:
            for u, h in rows: x, z = bearing_pt(b, self.lip(b) + u); V += [r4(x), r4(self.y(b, h)) if (u, h) != self.section[-1] else 0, r4(z)]
        self.net(name, V, F, n, m, role, about, **kw)
    def net(self, name, V, F, n, m, role, about, **kw):
        for i in range(n):
            j = (i + 1) % n
            for k in range(m - 1): a, b, c, d = i * m + k, j * m + k, j * m + k + 1, i * m + k + 1; F += [a, b, c, a, c, d]
        self.K.add(name, {"type": "mesh", "verts": V, "faces": F, "walked": True, **kw}, about, role)
    def green(self, name, role, rings=6, about=None):
        V, F = [], []; n, m = len(self.B), rings + 1
        for b in self.B:
            for k in range(rings + 1): x, z = bearing_pt(b, max(.5, self.lip(b) * k / rings)); V += [r4(x), .06, r4(z)]
        o = len(V) // 3; V += [0, .06, 0]
        for i in range(n): F += [o, ((i + 1) % n) * m, i * m]
        self.net(name, V, F, n, m, role, about)
    def dig(self):
        """strips that hold the whole ditch, under which the plain is opened"""
        rs = [self.lip(b) for b in range(0, 360, 5)]; ri, ro = min(rs) - .5, max(rs) + next(u for u, h in self.section if u and h >= 0) + .5; n = 20; zs = [-ro * math.cos(math.pi * k / n) for k in range(n + 1)]; out = []
        for a, b in zip(zs, zs[1:]):
            w, v = math.sqrt(ro * ro - (0 if a * b < 0 else min(a * a, b * b))), math.sqrt(max(0, ri * ri - max(a * a, b * b)))
            out += [[r4(-w), r4(a), r4(-v), r4(b)], [r4(v), r4(a), r4(w), r4(b)]]
        return out


def stones(K, name, kinds, places, seed, about=None, role="stone"):
    """`places` [(x, z, yaw)] shared out among the parts `kinds`"""
    R = random.Random(seed); by = {}
    for x, z, yaw in places: by.setdefault(R.randrange(len(kinds)), []).append([r4(x), .05, r4(z), r4(yaw + R.uniform(-.14, .14))])
    for i, (k, at) in enumerate(sorted(by.items())): K.add(f"{name} {i + 1}", {**kinds[k], "at": at}, about if not i else None, role)


def sarsens(seed, h0, h1, n):
    """broad ones and tall ones by turns, as at Avebury"""
    R = random.Random(seed); out = []
    for k in range(n): h = R.uniform(h0, h1); w = h * (R.uniform(.38, .5) if k % 2 else R.uniform(.75, 1.0)); out.append(rough_stone(r4(w), r4(h * R.uniform(.24, .32)), r4(h), seed=seed + k, sink=.5, n=2.6, taper=.8 if k % 2 else .62, rough=.11, sides=12, flat_top=False))
    return out


def slab(w, h, t, lean, notch=0.0):
    """a flagstone slab on end: parallel sides, the head split off on the slant"""
    P = [(-w / 2, -.5), (w / 2, -.5), (w * .5, h * .55), (w * .47, h * (1 - lean)), (w * (.2 - notch), h * (1 - lean * .25)), (-w * .3, h), (-w * .47, h * .96), (-w * .52, h * .5)]
    M = Mesh(); M.rings([[(x * f, y if y < 0 else y * (1 - .012 * (f < 1)), z) for x, y in P] for z, f in ((-t / 2, .95), (-t * .3, 1), (t * .3, 1), (t / 2, .95))]); return M.part()


def avebury():
    C = (61.0, -55.9); rel = lambda P: [(x - C[0], z - C[1]) for x, z in P]
    known = rel([(-99.3, 9.5), (-46, 66.6), (4.4, 107.8), (13.9, 115.2), (-12.8, 93.1), (35.5, 119.9), (46.7, 118.6), (24.9, 117.9), (-30.3, 80.9), (67.9, 116.4), (-113.5, -65.9), (-75.8, -161.7), (57.3, 118.2), (79.9, 113.5), (-109.7, -89.2), (-103.3, -109.5), (-106.5, -99.1), (-66.1, -169.4), (-98.9, -124.4),
                 (-101.1, -117.2), (-112, -77.8), (-93.6, -134.7), (-53.2, 68), (-4.8, 99.9), (-19.9, 87.8), (-47.1, -181.7), (-62.6, 52.9), (-70.1, 45.1), (-88.3, 23.9), (-56.6, -175.7), (-88.9, -144.9), (-77.2, 36.2), (-37.8, -187.4), (-36.9, 74.5), (-93.7, 18), (-82.1, -153.3), (-82.6, 30)])
    portals = rel([(103.5, 108.8), (114.4, 102.9), (-24.1, -193.7)]); pol = sorted((bear(x, z), math.hypot(x, z)) for x, z in known + portals)
    def ring(b):
        """the ring's radius at a bearing, the known stones' drawn together"""
        w = [(math.exp(-(turn(b, c) / 9) ** 2), r) for c, r in pol]; return (sum(a * r for a, r in w) + 170 * 1e-2) / (sum(a for a, _ in w) + 1e-2)
    GAPS = [(163.5, 5.5), (260.5, 5.5), (335.5, 5.5), (73.0, 5.5)]
    SEC = [(0, 0), (1.5, -1.3), (7.0, -9.0), (13.5, -9.0), (19.3, -1.0), (21, 0), (25, .1), (27, 2.2), (32, 5.4), (35.5, 6.0), (39, 5.3), (50, .6), (54, .0), (62, -.06)]
    H = Henge(lambda b: ring(b) + 7.5, SEC, GAPS, step=2.5, edge=7.0); K = H.K
    H.band("ditch", 0, 21, "chalk", "THE DITCH, nine metres deep in the white chalk, dug with picks of antler and shoulder blades of oxen; today it is silted up to half"); H.green("inner field", "grass", about="the field inside, eleven hectares and a half with the earthwork"); H.band("bank", 21, 50, "bank", "THE BANK outside it, where a fort would have it inside: this was made to enclose, not to defend"); H.band("outer field", 50, 62, "grass")
    fill = []; bs = [b for b, _ in pol]
    for a, b in zip(bs, bs[1:] + [bs[0] + 360]):
        n = round((b - a) / 3.67); fill += [a + (b - a) * k / n for k in range(1, n)] if n > 1 else []
    outer = [(x, z) for x, z in known] + [bearing_pt(b, ring(b)) for b in fill if all(turn(b, g) > 2.6 for g, _ in GAPS)]
    face = lambda x, z, c=(0, 0): (x, z, -rad(bear(x - c[0], z - c[1])))
    stones(K, "outer ring", sarsens(11, 2.9, 4.3, 12), [face(*p) for p in outer], 3, "THE OUTER RING, the largest of all stone circles: blocks of sarsen dragged here from the downs, chosen for their shapes and never dressed")
    door = [*portals, *(bearing_pt(g + s * 3.2, ring(g)) for g, s in ((335.5, 1), (260.5, -1), (260.5, 1), (73, -1), (73, 1)))]; stones(K, "portal stones", sarsens(40, 4.6, 5.3, 4), [face(*p) for p in door], 5, "the largest at the ways in")
    N, Sx = rel([(56.0, -99.0)])[0], rel([(99.0, 12.5)])[0]
    for nm, c, r, n, b0, ab in (("northern ring", N, 49.5, 27, 25, "THE TWO INNER RINGS, each as large as any other circle in the land"), ("southern ring", Sx, 51.6, 29, 180.3, None)): stones(K, nm, sarsens(60 + n, 2.6, 3.9, 8), [face(*bearing_pt(b0 + 360 * k / n, r, *c), c) for k in range(n)], n, ab)
    for k, (p, w, h, yaw) in enumerate((((55.6, -104.2), 4.9, 4.4, .55), ((60.3, -98.6), 2.4, 4.9, .55 + math.pi / 2), ((52.0, -98.2), 2.4, 4.6, .55 + math.pi / 2))): x, z = rel([p])[0]; K.add(f"cove {k + 1}", {**rough_stone(w, 1.1, h, seed=90 + k, sink=.5, taper=.75, rough=.07, flat_top=False), "at": [[r4(x), .05, r4(z), yaw]]}, "THE COVE, three great slabs about an open square in the middle of the northern ring" if not k else None)
    x, z = rel([(99.1, 13.5)])[0]; K.add("obelisk", {**rough_stone(2.1, 1.9, 5.5, seed=99, sink=.5, taper=.6, rough=.08, flat_top=False), "at": [[r4(x), .05, r4(z), .3]]}, "the tallest stone, in the middle of the southern ring, and a row of small ones beside it")
    stones(K, "small row", sarsens(120, 1.1, 1.8, 5), [(*p, 1.45) for p in rel([(80.9, 9.1), (81.9, 13.8), (83.9, 19.1), (84.5, 23.4), (84.9, 28.0), (80.2, 3.6), (79.6, -2.2), (79.0, -8.0)])], 8)
    K.write("avebury", "Avebury Henge", era="2600 BC - 1300", region="England (Wiltshire)", railing=False, site={"dig": H.dig()}, signature=["ditch", "bank", "outer ring 1", "cove 1"],
            about=("AVEBURY in Wiltshire, the largest stone circle in the world, as it stood about 2400 BC: a ditch nine metres deep in the white chalk, a bank round it, a ring of some hundred rough blocks of sarsen on its brink and two smaller rings inside, each the size of a whole circle elsewhere. What was done here nobody knows. "
                   "In the Middle Ages the villagers began to bury the stones, and later broke them with fire and water to build their houses; thirty-odd stand again. The village, which has grown into the middle of it, is left out, and the lost stones are filled in at the spacing of the known ones. " + CREDIT + "(code/tools/archgen/henges.py)"),
            finish_about="Turf, white chalk, grey sarsen.", stone={"color": "#9a968b", "accent": "#817d73", "pat": "sarsen"}, rules=rules(K, "sarsen", {"chalk": ["#dcd8cb", "#cdc8b9", "#e8e5da", "#b9b4a4"], "bank": ["#c9c6ae", "#b4b592", "#d8d4c2", "#9da37c"]}))


def rules(K, pal, earth):
    return [{"parts": K.roles["grass"], "pattern": "materials/grass", "palette": "lawn" if "heath" not in earth else earth["heath"], "scale": 3}, *[{"parts": K.roles[r], "pattern": "stone/sand", "palette": p, "scale": 3} for r, p in earth.items() if r in K.roles], {"pattern": "stone/sarsen", "palette": pal}]


FLAG = ["#8f8c80", "#7e7c72", "#a19d8f", "#66655d"]
def brodgar():
    H = Henge(lambda b: 56.0, [(0, 0), (.8, -1.0), (2.2, -3.0), (6.8, -3.0), (8.2, -1.0), (9, 0), (12, .25), (16, 0), (20, -.06)], [(315, 1.7), (135, 1.7)], step=3.0, edge=2.6); K = H.K
    H.band("ditch", 0, 9, "rock", "THE DITCH, cut three metres down into the living rock with stone tools, some eighty thousand working hours; two causeways lead over it"); H.green("heath", "grass", about="heather and rough grass inside"); H.band("outer heath", 9, 20, "grass")
    R = random.Random(27); kinds = [slab(r4(R.uniform(.95, 1.6)), r4(h), r4(R.uniform(.25, .42)), R.uniform(.08, .32), R.uniform(0, .25)) for h in (2.1, 2.4, 2.7, 3.0, 3.1, 3.4, 3.6, 3.9, 4.3, 4.7)]
    at = [(*bearing_pt(6 * k + 3, 52.0), -rad(6 * k + 3) + (math.pi if R.random() < .5 else 0)) for k in range(60)]
    stones(K, "ring stones", kinds, at, 14, "THE RING: sixty slabs of flagstone on end, set to an almost perfect circle; twenty-seven still stand")
    K.write("ring-of-brodgar", "Ring of Brodgar", era="2500 BC - today", region="Scotland (Orkney)", railing=False, site={"dig": H.dig()}, signature=["ditch", "ring stones 1"],
            about=("THE RING OF BRODGAR on the narrow neck of land between two lochs in Orkney, as it stood when it was whole, about 2400 BC: sixty thin slabs of flagstone in a true circle 104 m across, and round it a ditch cut in the solid rock, with two ways in and no bank. Nobody has dug in its middle to this day. "
                   "Twenty-seven stones still stand, the tallest 4.7 m; lightning split one in 1980. The single slabs' shapes are estimated. (code/tools/archgen/henges.py)"),
            finish_about="Grey-green flagstone, heather and rough grass.", stone={"color": FLAG[0], "accent": FLAG[3], "pat": "sarsen"}, rules=rules(K, FLAG, {"heath": ["#7c7a4c", "#6b6a42", "#8d8358", "#75604f"], "rock": ["#8a867a", "#77746a", "#9a9688", "#625f57"]}))


def stenness():
    C = (-.7, -4.2); known = [(-10.2, 8.7), (-2.7, 11.8), (-6.5, -18.6), (-15.9, -7.1), (14.6, -8.9), (1.6, -19.3), (12.7, -13.7), (3.9, 10.8)]; P = [(x - C[0], z - C[1]) for x, z in known] + [bearing_pt(b, 16.0) for b in (103, 134, 249, 308)]
    H = Henge(lambda b: 18.6, [(0, 0), (.5, -.9), (1.3, -2.1), (2.9, -2.1), (3.7, -.9), (4.2, 0), (5.4, .1), (7.4, .9), (8.4, .95), (11, 0), (15, -.06)], [(29, 1.8)], step=6.0, edge=1.8); K = H.K
    H.band("ditch", 0, 4.2, "rock", "the ditch, cut in the rock"); H.green("turf", "grass", 4); H.band("outer turf", 4.2, 15, "grass")
    hs = [4.9, 5.7, 5.0, 2.3, 4.2, 4.6, 5.2, 4.4, 4.0, 4.8, 3.9, 5.4]; R = random.Random(12)
    for k, ((x, z), h) in enumerate(zip(P, hs)): K.add(f"stone {k + 1}", {**slab(r4(R.uniform(1.2, 2.0)), h, r4(R.uniform(.24, .38)), R.uniform(.12, .34), R.uniform(0, .2)), "at": [[r4(x), .05, r4(z), r4(-rad(bear(x, z)) + (math.pi if k % 2 else 0))]]}, "THE STONES, twelve once, thin as doors and up to 5.7 m high, their heads broken off on the slant" if not k else None)
    M = Mesh()
    for s in (-1, 1): M.box(0, s * .95, 2.2, .3, -.2, .28); M.box(s * .95, 0, .3, 1.6, -.2, .28)
    K.add("hearth", M.part(at=[[0, 0, 0, .25]]), "THE HEARTH in the middle, four slabs about a square, like the one in every house of the time"); K.add("ashes", Mesh().box(0, 0, 1.6, 1.6, .0, .1).part(at=[[0, 0, 0, .25]]), None, "ash")
    rs = rules(K, FLAG, {"rock": ["#8a867a", "#77746a", "#9a9688", "#625f57"]}); rs.insert(0, {"parts": ["ashes"], "color": "#57524b", "accent": "#47433d", "pat": "plaster"})
    K.write("stones-of-stenness", "Stones of Stenness", era="3100 BC - today", region="Scotland (Orkney)", railing=False, site={"dig": H.dig()}, signature=["stone 2", "hearth", "ditch"],
            about=("THE STONES OF STENNESS in Orkney, a mile from the Ring of Brodgar and centuries older, perhaps the first henge of all, about 3000 BC: twelve slabs of flagstone up to 5.7 m high and only a hand's breadth or two thick, with a ditch and a bank round them, one way in, and a great square hearth in the middle where people ate. "
                   "It is shown whole. Four stones stand today; a tenant farmer, tired of visitors, began to blow them up in 1814 and was stopped. " + CREDIT + "(code/tools/archgen/henges.py)"),
            finish_about="Grey flagstone and turf.", stone={"color": FLAG[0], "accent": FLAG[3], "pat": "sarsen"}, rules=rs)


if __name__ == "__main__":
    for n in sys.argv[1:] or ("avebury", "brodgar", "stenness"): globals()[n]()
