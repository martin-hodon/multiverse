# CHAND BAORI, the stepwell at Abhaneri in Rajasthan (8th-9th century), to be walked down to its water.
#     python3 code/tools/archgen/stepwell.py
# PUBLISHED (Wikipedia, ShowCaves, Incredible India): 35 m square at the top, about 30 m deep, some 3,500 narrow steps in 13 storeys on three sides, a set of pavilions one above another on the fourth, a pillared
# verandah of later date round the top. ESTIMATED: the terraces' width and with it the size of the tank, how many pairs of flights stand on each terrace, the pavilions' storeys, bays and balconies, the verandah.
# NOT BUILT: the carved pieces kept in the verandah, the reliefs of Durga and Ganesha in their niches, the temple of Harshat Mata beside it.
# THE WHOLE WELL IS TWO SHAPES: one stepped section swept round three sides, and one pair of flights, stepped up and down again, set on every terrace half a pitch aside of the pairs above -- so that whoever comes
# down a flight stands between two pairs, at the head of the next. The fourth side, the pavilions, is at -z.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import FLAT, at, lobed, op, r4, wall_at
from monument import Site, box

G, HALF, TIERS, DROP, LEDGE = .1, 17.5, 13, 2.3, .8                 # the ground, the well's half width, its storeys, each one's height and terrace
STEPS, GO, HEAD, DEEP, GAP = 11, .22, .6, .72, .8                  # a flight: its steps, a tread, the landing at its head, how far it stands out; the way left between two pairs
FRONT, FLOORS = -12.9, TIERS // 2                                   # the pavilions' front, their storeys below ground (two terraces to each)
O = [at(0, 0, 0)]; Q = math.pi / 2
level = lambda k: r4(G - DROP * k)
half = lambda k: r4(HALF - LEDGE * k)
FOOT = r4(HEAD / 2 + (STEPS - 1) * GO); PITCH = 2 * FOOT + GAP


def section():
    """the three sides' section, terrace under terrace, and the ground behind it"""
    down = [p for k in range(TIERS) for p in ([LEDGE * k, level(k)], [LEDGE * k, level(k + 1)])]
    return [[r4(x), y] for x, y in [[-1.5, G]] + down + [[LEDGE * TIERS, level(TIERS)], [LEDGE * TIERS, level(TIERS) - 1], [-1.5, level(TIERS) - 1]]]


def pair():
    """a pair of flights from one landing down to both sides, as an outline"""
    r = DROP / STEPS; up = [q for i in range(STEPS) for q in ([-FOOT + GO * i, r * i], [-FOOT + GO * i, r * (i + 1)])]
    return [[r4(x), r4(y)] for x, y in up + [[-x, y] for x, y in up[::-1]]]


def stations(lo, hi, k):
    """where the pairs stand along a terrace from lo to hi: every pitch, the next storey's half a pitch aside"""
    off = PITCH / 2 * (k % 2); return [x for x in [PITCH * i + off for i in range(-6, 7)] if lo + FOOT <= x <= hi - FOOT]


def flights():
    P = []
    for k in range(TIERS):
        a, y = half(k) - DEEP, level(k + 1); inner = half(k + 1)
        P += [at(x, y, a, 2 * Q) for x in stations(-inner, inner, k)] + [at(s * a, y, z, -s * Q) for s in (1, -1) for z in stations(FRONT + .6, inner, k)]
    return P


def main():
    S = Site("chand-baori", "Chand Baori"); D, A = S.D, S.D.add; bottom = level(TIERS); rim = HALF + 9.5; back = HALF + 1.5
    # the court round the well, the well
    for nm, x0, z0, x1, z1 in (("court south", -rim, back, rim, rim), ("court east", back, -back, rim, back), ("court west", -rim, -back, -back, back), ("court north", -rim, -rim, rim, -back)):
        A(nm, box(x1 - x0, z1 - z0, G + .5, [at((x0 + x1) / 2, -.5, (z0 + z1) / 2)], walked=True), about="the court round the well" if nm.endswith("south") else None)
    A("tank floor", box(2 * half(TIERS), HALF + half(TIERS), 1, [at(0, bottom - 1, (half(TIERS) - HALF) / 2)], walked=True), about="the floor of the tank")
    A("terraces", {"type": "sweep", "sharp": True, "step": 60, "path": [[HALF, 0, -HALF], [HALF, 0, HALF], [-HALF, 0, HALF], [-HALF, 0, -HALF]], "profile": section(), "walked": True, "at": O}, about="THE THIRTEEN TERRACES on three sides, each .8 m wide")
    P = flights(); A("flights", {"type": "screen", "outline": pair(), "t": DEEP + .02, "walked": True, "at": P}, about=f"THE FLIGHTS: {len(P)} pairs, {len(P) * (2 * STEPS - 1)} steps, set half a pitch aside from storey to storey")
    A("back wall", box(2 * back, 1.5, G - bottom + 1, [at(0, bottom - 1, -HALF - .75)], walked=True), about="the fourth side, sheer behind the pavilions")
    # the pavilions, a floor at every second terrace from edge to edge of it
    depth = HALF + FRONT; mid = (FRONT - HALF) / 2; t = .4
    for j in range(FLOORS + 1):
        w, y = half(2 * j), level(2 * j); nm = f"gallery {j + 1}"; h = 2 * DROP - t; under = half(2 * j + 2)
        A(nm + " floor", box(2 * w, depth, t, [at(0, y - t, mid)], walked=True), about="THE PAVILIONS, a gallery over a gallery down to the water" if j == 0 else None)
        if j == FLOORS: break
        bays = max(3, 2 * round(under / 2.6) - 1); step = 2 * (under - .5) / (bays + 1); xs = [-under + .5 + step * i for i in range(bays + 2)]; y0 = level(2 * j + 2)
        rows = [at(x, y0, z) for x in xs for z in (FRONT - .35, (FRONT - HALF) / 2 - .2)]; up = lambda dy: [[x, r4(q + dy), z, a] for x, q, z, a in rows]
        A(nm + " pillars", box(.42, .42, h, rows), about="square pillars with brackets" if j == 0 else None); A(nm + " pillar feet", box(.62, .62, .35, rows)); A(nm + " brackets", box(1.15, .5, .28, up(h - .62))); A(nm + " beams", box(2 * under, .5, .34, [at(0, y0 + h - .34, FRONT - .35), at(0, y0 + h - .34, mid - .2)]))
    A("tank front", box(2 * half(TIERS), depth, level(2 * FLOORS) - t - bottom, [at(0, bottom, mid)]), about="the plinth they stand on in the tank")
    # two covered balconies stand out of each of the upper galleries
    balcony = [(s * 3.6, level(2 * j)) for j in range(1, 4) for s in (-1, 1)]; out = 1.5; zb = FRONT + out / 2; spot = lambda dy, z=zb: [at(x, y + dy, z) for x, y in balcony]
    A("balcony floors", box(2.4, out + .1, .3, spot(-.3, zb - .05), walked=True), about="the BALCONIES, roofed like small shrines"); A("balcony brackets", box(.3, out - .3, .55, [at(x + d, y - .85, FRONT + (out - .3) / 2) for x, y in balcony for d in (-.8, .8)]))
    A("balcony pillars", box(.22, .22, 2.3, [at(x + d, y, FRONT + out - .16) for x, y in balcony for d in (-1.05, 1.05)])); A("balcony eaves", box(2.9, out + .3, .16, spot(2.3, zb + .1))); A("balcony roofs", {"type": "pyramid", "base": 1.75, "height": .8, "at": spot(2.46)})
    A("balcony parapets", box(2.1, .14, .8, spot(0, FRONT + out - .1)))
    # the pavilion over the ground, and the verandah round the court
    arch = lambda x: op(x, 2.0, 0, 2.2, lobed(5), glass=False); n = 11; span = 3.0; L = 2 * back; zv = back + 3.4; row = [arch((i - (n - 1) / 2) * span) for i in range(n)]
    A("pavilion", {"type": "enclosure", "plan": {"rect": [22, r4(depth)]}, "thickness": .45, "height": 4.2, "glass": False, "faces": {**{f: [arch(x) for x in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)] for f in "02"}, "1": [arch(0)], "3": [arch(0)]}, "at": [at(0, G, mid)]}, about="the PALACE's pavilion over them, looking down into the well through cusped arches")
    A("pavilion roof", box(23, depth + 1, .35, [at(0, G + 4.2, mid)]))
    A("chhatri pillars", box(.26, .26, 1.9, [at(x + a, G + 4.55, mid + b) for x in (-9, 9) for a in (-1, 1) for b in (-1, 1)])); A("chhatri eaves", box(3.0, 3.0, .2, [at(x, G + 6.45, mid) for x in (-9, 9)]))
    A("chhatri domes", {"type": "dome", "radius": 1.35, "thickness": .14, "at": [at(x, G + 6.65, mid) for x in (-9, 9)]}, about="two CHHATRIS on its roof")
    sides = lambda f: [f(0, 0), f(1, Q), f(-1, -Q)]; place = lambda z, t_: [wall_at(0, G, z, 0, t_), wall_at(z, G, 0, Q, t_), wall_at(-z, G, 0, -Q, t_)]
    A("verandah front", {"type": "wall", "width": r4(L), "height": 3.8, "thickness": .4, "openings": [{**o, "at": r4(o["at"] + L / 2)} for o in row], "at": place(zv, .4)}, about="THE VERANDAH, added in Mughal times: cusped arches round three sides of the court")
    A("verandah back", box(L + 7.0, .5, 3.8, [at(0, G, zv + 3.4), at(zv + 3.4, G, 0, Q), at(-zv - 3.4, G, 0, -Q)])); A("verandah roof", box(L, 4.4, .3, [at(0, G + 3.8, zv + 1.6), at(zv + 1.6, G + 3.8, 0, Q), at(-zv - 1.6, G + 3.8, 0, -Q)]))
    A("water", box(2 * half(TIERS) - .02, half(TIERS) - FRONT - .02, .5, [at(0, bottom, (half(TIERS) + FRONT) / 2)], kind="water"), about="THE WATER, green and still, five or six degrees cooler than the ground above")
    st = ["#a8977a", "#8f7f64", "#736650", "#c2b293"]
    S.write("CHAND BAORI, Abhaneri, Rajasthan (8th-9th century, by tradition King Chanda of the Nikumbha line): a STEPWELL 35 m square and 30 m deep, some 3,500 steps in thirteen storeys on three sides, on the fourth galleries of pillars with balconies, one over "
            "another. The well held the rains through the dry months; down by the water it stays cool, and people gathered there. The arcade round the top came later. (code/tools/archgen/stepwell.py)",
            [{"parts": [n for n in D.parts if n.startswith("court")], "pattern": "stone/sand", "palette": ["#b9a27c", "#a8916c", "#c8b28c", "#98825f"]}, {"parts": ["water"], "color": "#4f6b3a", "accent": "#3d5630", "pat": "plaster", "_about": "green with algae"},
             {"parts": [n for n in D.parts if n.startswith(("verandah", "pavilion", "chhatri"))], "pattern": "stone/plaster", "palette": ["#cbb791", "#b8a47e", "#a18d69", "#ddcba8"]}, {"pattern": "stone/ashlar fine", "palette": st, "_about": "the grey-brown stone of the well"}],
            {"color": st[0], "accent": st[2], "pat": "ashlar"}, site={"dig": [[-back, -back, back, back]], "_dig": "the well, 30 m down"}, railing=False, era="800-today", region="India")


if __name__ == "__main__": main()
