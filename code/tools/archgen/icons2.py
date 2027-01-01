# THREE MORE LANDMARKS OF THE 20TH CENTURY AND AFTER (2026-12-29), at their true size, all to be walked:
#   guggenheim-new-york   New York, Frank Lloyd Wright, 1956-59 (the tower behind: Gwathmey Siegel, 1992)
#   cn-tower              Toronto, WZMH Architects with John Andrews, 1973-76
#   taipei-101            Taipei, C. Y. Lee & Partners, 1999-2004
#     python3 code/tools/archgen/icons2.py [name...]
# WELL KNOWN and ESTIMATED: over each building's function. Around each only its own ground.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import at, r4
from monument import box
from meshkit import Mesh
from ravenna import rails
from towers import FLAT, Tower, cw, lengths, SR, G
from towers_east import O, PAVE, Q, SHAFT, STEEL, T2, circ, glass, lit, order, turned, wall
from icons import WELL, finish, lerp, polar, turns

helix = lambda r, y, turns, start=0: {"helix": {"r": r, "y": y, "turns": turns, "from": start}}
ring_wall = lambda r, y0, y1, t=.3: [(r - t, y0), (r, y0), (r, y1), (r - t, y1)]


# ---- THE GUGGENHEIM MUSEUM, NEW YORK ------------------------------------------------------------------------------------------------
# WELL KNOWN: one ramp winding six times up round an open well under a glass dome, the wall outside leaning out wider at every turn with a strip of light between the turns; the well 29 m high; the small rotunda (the
# Monitor) at the other end, a long band over the entrance tying the two together; behind them the limestone tower of 1992. +z is Fifth Avenue, +x south.
# ESTIMATED: the radii, the band's height, the tower's grid. NOT BUILT: the triangular stair, the lift, the side galleries, the theatre under the rotunda.
def guggenheim():
    T = Tower("guggenheim-new-york", "Guggenheim Museum, New York"); A = T.A
    WELL_R, R0, R1, TURNS, RISE, START, CX = 9.4, 13.6, 18.0, 6, 3.95, 45, 13.0; TOP = G + TURNS * RISE; here = [at(CX, 0, 0)]
    A("ground", box(66, 46, G, [at(0, 0, -5)], walked=True), about="the pavement on Fifth Avenue")
    # the ramp grows as it climbs: its section drawn out with the height, its inner edge plumb over the well
    A("ramp", {"type": "sweep", "path": helix([WELL_R] * 2, [G, TOP], TURNS, START), "step": 1.2, "profile": [[0, -.35], [R0 - WELL_R, -.35], [R0 - WELL_R, 0], [0, 0]], "scale": [[G, 1], [TOP, r4((R1 - WELL_R) / (R0 - WELL_R))]], "walked": True, "at": here},
      about="THE RAMP, 400 m of it, at a slope of one in twenty")
    A("parapet", {"type": "sweep", "path": helix([WELL_R] * 2, [G, TOP], TURNS, START), "step": 1.0, "profile": [[-.02, -.36], [.18, -.36], [.18, .95], [-.02, .95]], "at": here}, about="its parapet, low and plain")
    k = 1 / TURNS; outer = lambda dy: helix([lerp(R0, R1, k), R1], [r4(G + RISE + dy), r4(TOP + dy)], TURNS - 1, START)
    A("shell", {"type": "sweep", "path": outer(0), "step": 1.0, "profile": [[-.3, -.75], [0, -.75], [.62, 2.45], [.32, 2.45]], "at": here}, about="THE SHELL: a ribbon of gunite leaning outward, wider at every turn")
    A("light", {"type": "sweep", "path": outer(0), "step": 1.2, "profile": [[-.12, 2.4], [-.06, 2.4], [-.06, 3.25], [-.12, 3.25]], "at": here}, about="the strip of light over each turn")
    A("light sill", {"type": "sweep", "path": outer(0), "step": 1.2, "profile": [[-.14, 2.33], [.4, 2.33], [.4, 2.45], [-.14, 2.45]], "at": here})
    hb = 28.6; A("crown", turned([(R1 + .1, TOP - .8), (R1 + .75, TOP + .1), (R1 + .75, hb), (R1 + .4, hb), (R1 + .3, TOP + .2), (R1 - .2, TOP - .8)], 72).part(at=here), about="the top turn's wall, level all round")
    A("roof", turned([(R1 + .5, hb - .9), (R1 + .5, hb - .5), (WELL_R - .2, hb - .3), (WELL_R - .2, hb - .9)], 72).part(at=here), about="its roof, open over the well")
    dome = [(r4((WELL_R - .1) * math.cos(a)), r4(hb - .35 + 3.0 * math.sin(a))) for a in [Q * i / 8 for i in range(9)]]; dome[-1] = (.02, dome[-1][1])
    A("dome glass", turned(dome + [(max(.01, r - .08), y - .08) for r, y in dome[::-1]], 48).part(at=here), about="THE DOME of glass, twelve ribs to it")
    A("dome ribs", rails([[*polar(r + .04, T2 * j / 12, y + .04), *polar(r2 + .04, T2 * j / 12, y2 + .04)] for j in range(12) for (r, y), (r2, y2) in zip(dome, dome[1:])], .3) | {"at": here})
    a = math.radians(START); A("ramp end", box(R1 - WELL_R, .25, 1.1, [at(CX + (R1 + WELL_R) / 2 * math.sin(a), TOP, (R1 + WELL_R) / 2 * math.cos(a), a + Q)]), about="the wall where the ramp ends")
    # the ground floor under it, drawn in, with its doors toward the avenue under the end of the ramp's first turn
    n, h0 = 24, G + RISE - .7 - G; doors = (0, 1, 23)
    A("drum", {"type": "enclosure", "plan": {"sides": n, "radius": 14.2}, "thickness": .3, "height": r4(h0), "interior": True, "openings": [], "faces": lit(14.2, n, h0, doors, 1.0), "at": here}, about="the ground floor, drawn in under the ramp")
    A("drum head", turned([(14.2, G + h0 - .01), (15.2, G + h0 - .01), (15.2, G + h0 + .45), (13.7, G + h0 + .45), (13.7, G + h0 - .01)], 48).part(at=here))
    # the long band and the Monitor
    y0, y1 = 4.0, 7.4; well = {"radius": 14.6, "sides": 48, "at": [CX, 0]}; X0, X1, Z0, Z1 = -29.5, 29.5, -15.4, 15.2
    plan = [(X0, Z1), (X0, Z0), (X1, Z0), (X1, 2.0)] + [(r4(CX + 16.5 * math.sin(a)), r4(16.5 * math.cos(a) - 1.3)) for a in [math.radians(78 - 13 * i) for i in range(7)]]
    A("band", {"type": "sweep", "path": [[x, y0, z] for x, z in plan], "sharp": True, "closed": True, "step": 40, "profile": [[-.2, 0], [.2, 0], [.2, y1 - y0], [-.2, y1 - y0]], "at": O}, about="THE LONG BAND over the entrance, from one rotunda to the other")
    for nm, y, t in (("band floor", y0 + .15, .35), ("band roof", y1 - .75, .4)): T.D.add(nm, {"type": "prism", "plan": {"points": [[x, z] for x, z in plan], "well": well}, "height": t, "at": [at(0, y, 0)], "flatRoof": True})
    MX, MZ, MR = -17.5, 2.5, 9.2; M = lambda *p: turned(list(p), 48)
    A("monitor foot", {"type": "enclosure", "plan": {"sides": 16, "radius": 7.6}, "thickness": .3, "height": y0, "interior": True, "openings": [], "faces": lit(7.6, 16, y0, (0, 1, 15), .8), "at": [at(MX, G, MZ)]}, about="under the Monitor: the bookshop")
    A("monitor", M((MR, y1 - .3), (MR + .3, y1 + 3.0), (.05, y1 + 3.0), (.05, y1 - .3)).rings([circ(MR + .2, y1 + 4.0, 48), circ(MR + .5, y1 + 7.4, 48)]).rings([circ(MR - 2.6, y1 + 8.4, 48), circ(MR - 2.4, y1 + 9.6, 48)]).part(at=[at(MX, 0, MZ)]), about="THE MONITOR, the small rotunda: offices once, galleries now")
    A("monitor windows", M((MR - .5, y1 + 2.9), (MR - .5, y1 + 4.1), (.05, y1 + 4.1), (.05, y1 + 2.9)).rings([circ(MR - 2.9, y1 + 7.3, 48), circ(MR - 2.9, y1 + 8.5, 48)]).part(at=[at(MX, 0, MZ)]), about="its bands of windows")
    A("piers", box(1.0, 1.0, y0 + .2, [at(x, G, z) for x, z in ((-28.2, 13.8), (-28.2, -14.0), (-7.5, 13.4), (-5.0, -14.0), (28.2, -14.0))]))
    # the tower of 1992
    A("annex", box(35, 10, 41, [at(-10, G, -21.5)]), about="THE TOWER of 1992 behind, a plain slab of limestone in a grid (Gwathmey Siegel)")
    A("annex grid", rails([[-27.5 + 3.5 * i, y0 + 4, -16.48, -27.5 + 3.5 * i, 41.1, -16.48] for i in range(11)] + [[-27.5, y0 + 4.1 + 3.69 * j, -16.48, 7.5, y0 + 4.1 + 3.69 * j, -16.48] for j in range(10)], .12))
    from lettering import raised
    A("name", raised("THE SOLOMON R GUGGENHEIM MUSEUM", h=.62, y=y0 + .25, z=Z1 + .2, x=-8, width=33), about="its name along the band's foot")
    A("fountain", turned([(3.4, G), (3.4, G + .45), (3.0, G + .45), (3.0, G + .2), (.05, G + .2), (.05, G)], 40).part(at=[at(CX, 0, 0)]), about="the pool at the well's foot")
    T.items("benches", "furniture/bench", [(CX + 6.6 * math.sin(a), G, 6.6 * math.cos(a), math.degrees(a)) for a in (Q, 2 * Q, 3 * Q)])
    order(T, ["ground"], ["parapet", "ramp end", "light", "light sill", "roof", "dome glass", "dome ribs", "name", "annex grid", "monitor windows"])
    GUN = {"color": "#e9e5da", "accent": "#d8d3c6", "pat": "plaster"}
    finish(T, "THE SOLOMON R. GUGGENHEIM MUSEUM, New York (Frank Lloyd Wright, designed 1943-59, built 1956-59; the tower by Gwathmey Siegel, 1992): one ramp round one room. WELL KNOWN: six turns, a well 29 m high under a glass dome, the shell wider at every turn. ESTIMATED: the radii, the heights of the band and the Monitor. The whole ramp is walked, from the pool to the top. NOT BUILT: the lift, the side galleries, the theatre.",
           [glass(["light", "dome glass", "drum glass", "monitor foot glass"], .35, "#c8d8dc", "#a9bdc4"), {"parts": ["monitor windows"], "color": "#3d474d", "accent": "#323b40", "pat": "plaster", "moss": False}, {"parts": ["annex"], "color": "#cfc8b8", "accent": "#bfb7a6", "pat": "plaster"}, {"parts": ["annex grid"], "color": "#a59d8c", "accent": "#958d7c", "pat": "plaster"},
            {"parts": ["dome ribs", "name"], "color": "#8f9596", "accent": "#7d8384", "pat": "metal", "moss": False}, PAVE(["ground"], ("#b9b4a8", "#aaa598", "#c6c1b5", "#8f8a7e")), PAVE(["ramp"], ("#d9d4c8", "#cfcabd", "#e2ddd1", "#b5b0a3")), {"parts": ["fountain"], "color": "#8fb0b4", "accent": "#7c9ea3", "pat": "plaster"}, GUN],
           ("#e9e5da", "#a49d8d"), "1959", "New York", height=28.6)


# ---- THE CN TOWER -------------------------------------------------------------------------------------------------------------------
# WELL KNOWN: 553.33 m, the tallest tower of the world till 2007; a hexagonal core with three hollow legs tapering up to the round pod, seven storeys of it, with the glass floor at 342 m, the lookout at 346 and the
# turning restaurant at 351; the SkyPod at 447 m; the antenna set down in 39 pieces by a helicopter. ESTIMATED: the legs' sections, the pod's outline. NOT BUILT: the shops at the foot, the outside lifts' glass.
def cn_tower():
    T = Tower("cn-tower", "CN Tower"); A = T.A; HALL, GLASS, LOOK, DINE, SKY = 7.0, 342.0, 346.0, 351.0, 446.5
    core = lambda y: lerp(9.2, 5.6, min(1, y / 330)) if y < 330 else lerp(5.6, 3.6, (y - 330) / 113); reach = lambda y: core(y) + 24 * (1 - min(1, y / 332)) ** 1.9 + (1.2 if y < 332 else 0); half = lambda y: lerp(3.4, 2.2, y / 332)
    def section(y):
        """the core and its three legs in plan at the height y: twelve corners"""
        out = []
        for j in range(3):
            a = T2 * j / 3; d, s = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a)); w = half(y); q = core(y) * .95
            out += [(d[0] * r + s[0] * e * w, y, d[1] * r + s[1] * e * w) for r, e in ((q, -1), (reach(y), -1), (reach(y), 1), (q, 1))]
        return out
    ys = [HALL] + [r4(332 * i / 14) for i in range(1, 15)]; hole = lambda y: [(WELL * math.sin(a), y, WELL * math.cos(a)) for a in [math.atan2(x, z) for x, _, z in section(HALL)]]
    A("plaza", {"type": "column", "radius": 46, "height": G, "sides": 48, "at": O, "walked": True})
    A("shaft", Mesh().rings([section(y) for y in ys] + [hole(332), hole(HALL)], loop=True).part(at=O), about="THE SHAFT: a hexagonal core and three hollow legs, poured without a stop in a climbing form")
    foot = lambda y: [(e * half(y), y, r) for r, e in ((10.6, -1), (reach(y), -1), (reach(y), 1), (10.6, 1))]
    A("leg feet", Mesh().rings([foot(0), foot(HALL)]).part(at=turns(3)), about="the legs' feet, 33 m out")
    A("hall", {"type": "enclosure", "plan": {"sides": 18, "radius": 10.8}, "thickness": .3, "height": r4(HALL - G), "interior": True, "openings": [], "faces": lit(10.8, 18, HALL - G, (2, 3, 8, 9, 14, 15)), "at": [at(0, G, 0)]}, about="the hall between the legs")
    A("hall roof", turned([(12.2, HALL - .02), (12.2, HALL + .5), (WELL, HALL + .5), (WELL, HALL - .02)], 36).part(at=O))
    # the pod
    ring = lambda r, y, h, n=48: turned([(r, y), (r, y + h), (WELL, y + h), (WELL, y)], n)
    A("radome", turned([(8.6, 330.6), (14.6, 331.8), (17.6, 334.2), (18.2, 336.8), (17.4, 339.2), (15.6, 340.6), (WELL, 340.6), (WELL, 330.6)], 60).part(at=O), about="THE RADOME, a white ring round the microwave dishes")
    A("terrace", ring(18.0, 340.6, GLASS - 340.6, 60).part(at=O, walked=True), about="the open terrace at 342 m")
    for nm, r, y, h, n, d, about in (("terrace room", 14.6, GLASS, LOOK - .5 - GLASS, 24, (0, 6, 12, 18), "the room of the glass floor"), ("lookout", 17.6, LOOK, DINE - .5 - LOOK, 36, (), "THE LOOKOUT at 346 m"), ("restaurant", 16.6, DINE, 4.2, 36, (), "the restaurant, turning once in 72 minutes")):
        A(nm, {"type": "enclosure", "plan": {"sides": n, "radius": r}, "thickness": .12, "height": r4(h), "interior": True, "openings": [], "faces": lit(r, n, h, d, .25), "at": [at(0, y, 0)]}, about=about)
    A("lookout floor", ring(18.4, LOOK - .5, .5, 60).part(at=O, walked=True)); A("restaurant floor", ring(18.0, DINE - .5, .5, 60).part(at=O, walked=True))
    A("glass floor", {"type": "prism", "plan": {"rect": [6.0, 2.4]}, "height": .03, "at": [at(0, GLASS, 11.4)], "walked": True}, about="THE GLASS FLOOR: 342 m of air under it")
    y = DINE + 4.2; A("pod roof", turned([(17.4, y - .02), (17.6, y + .8), (12.0, y + 2.0), (11.6, y + 5.0), (7.4, y + 6.2), (WELL, y + 6.2), (WELL, y - .02)], 60).part(at=O), about="its roof, the plant on it")
    A("terrace rail", rails([[*polar(17.8, T2 * i / 48, GLASS + dy), *polar(17.8, T2 * (i + 1) / 48, GLASS + dy)] for dy in (.4, .8, 1.2) for i in range(48)] + [[*polar(17.8, T2 * i / 48, GLASS), *polar(17.8, T2 * i / 48, GLASS + 1.2)] for i in range(48)], .05))
    y += 6.2; top = SKY - 3.5
    A("upper shaft", Mesh().rings([circ(core(h), h, 6) for h in (y - .5, top)] + [circ(WELL, h, 6) for h in (top, y - .5)], loop=True).part(at=O), about="the core alone, six-sided")
    A("skypod dish", turned([(3.6, top - .02), (5.6, SKY - 1.2), (5.8, SKY), (WELL, SKY), (WELL, top - .02)], 36).part(at=O, walked=True), about="THE SKYPOD at 447 m")
    A("skypod", {"type": "enclosure", "plan": {"sides": 18, "radius": 5.5}, "thickness": .1, "height": 3.0, "interior": True, "openings": [], "faces": lit(5.5, 18, 3.0, (), .3), "at": [at(0, SKY, 0)]})
    A("skypod roof", turned([(5.8, SKY + 2.98), (5.8, SKY + 3.6), (3.2, SKY + 5.2), (3.0, SKY + 9.0), (.05, SKY + 9.0), (.05, SKY + 6.0), (WELL, SKY + 6.0), (WELL, SKY + 2.98)], 36).part(at=O))
    y = SKY + 9.0; M = Mesh()
    for r, r2, h in ((1.9, 1.6, 30), (1.25, 1.05, 28), (.75, .6, 24), (.35, .12, 0)): h = h or 553.33 - y; M.rings([circ(r, y - .1, 12), circ(r2, y + h, 12)]); y += h
    A("antenna", M.part(at=O), about="THE ANTENNA, to 553.33 m")
    T.elevator([(G, HALL - G), (GLASS, LOOK - .5 - GLASS), (LOOK, DINE - .5 - LOOK), (DINE, 4.2), (SKY, 3.0)], 6.7)
    T.items("tables", "furniture/tripod-table", [(*polar(14.4, T2 * j / 16, DINE), 0) for j in range(16)]); T.items("hall sofas", "furniture/sofa", [(*polar(7.6, T2 * (j + .5) / 3 + .2, G), math.degrees(T2 * (j + .5) / 3 + .2)) for j in range(3)])
    order(T, ["plaza"], ["terrace rail", "glass floor"]); CONC = {"color": "#bdb9b0", "accent": "#aba79e", "pat": "plaster"}
    finish(T, "THE CN TOWER, Toronto (WZMH Architects with John Andrews, 1973-76), raised by the Canadian National to carry signals over the skyscrapers. WELL KNOWN: 553.33 m, the glass floor at 342 m, the lookout at 346, the restaurant at 351, the SkyPod at 447. ESTIMATED: the legs' sections, the pod's outline. The hall and the four storeys up there are walked, a lift between.",
           [glass(["hall glass", "terrace room glass", "lookout glass", "restaurant glass", "skypod glass"], .28), glass(["glass floor"], .5), {"parts": ["radome", "pod roof", "skypod roof", "antenna"], "side": "out", "color": "#eceeee", "accent": "#d5d8d9", "pat": "plaster", "moss": False}, PAVE(["plaza"]), PAVE(["terrace", "lookout floor", "restaurant floor", "skypod dish"], ("#8f9392", "#838786", "#9b9f9e", "#6d7170")), SHAFT, {"parts": ["terrace rail"], **STEEL}, CONC],
           ("#bdb9b0", "#8d8a82"), "1976", "Ontario", height=553.33)


# ---- TAIPEI 101 ----------------------------------------------------------------------------------------------------------------------
# WELL KNOWN: 508 m, the tallest building of the world 2004-10; 101 storeys: a foot of 25 drawn in like a pyramid, then eight pods of eight storeys -- eight, the lucky number -- each leaning out at 7 degrees like a
# joint of bamboo; saw-toothed corners against the wind; coins over the foot, ruyi clouds on the pods; blue-green glass; the steel ball of 660 t and 5.5 m hung from the 92nd to the 87th storey to damp its sway;
# the view from the 89th storey (382 m) and the open deck on the 91st (391.8 m). ESTIMATED: the widths, the top. NOT BUILT: the mall beside it.
def taipei():
    T = Tower("taipei-101", "Taipei 101", (0, -11.5)); A = T.A; FOOT, POD, VIEW, DECK = 113.4, 33.6, 382.2, 391.8
    def plan(a, c=2.3):
        """a square of half side a, every corner stepped back twice"""
        q = [(a, -a + 2 * c), (a, a - 2 * c), (a - c, a - 2 * c), (a - c, a - c), (a - 2 * c, a - c)]; return [p for s in range(4) for p in [(x * [1, 0, -1, 0][s] - z * [0, 1, 0, -1][s], x * [0, 1, 0, -1][s] + z * [1, 0, -1, 0][s]) for x, z in q]]
    ring = lambda a, y, c=2.3: [(x, y, z) for x, z in plan(a, c)]; lx, lz = T.lift
    def hole(y):
        """the lift's well at the height y, a corner for each of a ring's"""
        P = plan(20); t0 = math.atan2(P[0][0], P[0][1]); return [(lx + WELL * math.sin(t0 - T2 * i / 20), y, lz + WELL * math.cos(t0 - T2 * i / 20)) for i in range(20)]
    solid = lambda sec: Mesh().rings([ring(a, y) for a, y in sec] + [hole(sec[-1][1]), hole(sec[0][1])], loop=True)
    H0 = 8.4; A("plaza", box(110, 110, G, O, walked=True))
    A("lobby", {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in cw(plan(30))]}, "thickness": .4, "height": r4(H0 - G), "interior": True, "openings": [], "faces": {str(i): [{"at": r4((j - 3) * 6.4), "width": 4.6 if j != 3 else 3.6, "sill": 0 if j == 3 else .3, "springing": 3.4 if j == 3 else 7.0, "head": FLAT, "glass": j != 3} for j in range(7)] for i, l in lengths(cw(plan(30))) if l > 40}, "at": [at(0, G, 0)]}, about="the hall")
    A("foot", solid([(31.2, H0), (23.4, FOOT - 6), (23.4, FOOT - .1)]).part(at=O), about="THE FOOT: 25 storeys, drawn in like a pyramid")
    A("foot ledges", solid([(31.9, H0 - .1), (31.9, H0 + 1.0)]).part(at=O))
    pods = [at(0, r4(FOOT + POD * i), 0) for i in range(8)]
    A("pods", solid([(21.0, -.1), (21.0, .9), (25.2, POD - 1.0), (22.2, POD - .1)]).part(at=pods), about="EIGHT PODS of eight storeys, each leaning out at 7 degrees over the one below, like the joints of a bamboo")
    A("pod lips", solid([(25.3, POD - 1.7), (25.8, POD - 1.6), (25.8, POD - .9), (25.3, POD - .8)]).part(at=pods), about="the edge over each pod")
    A("fins", rails([[x, .9, 21.05, x * 1.12, POD - 1.7, 25.1] for x in [-15 + 3 * j for j in range(11)]], .22) | {"at": [at(0, p[1], 0, Q * s) for p in pods for s in range(4)]})
    cloud = Mesh()
    for x, y, r in ((0, 0, 1.5), (-1.7, -.9, 1.05), (1.7, -.9, 1.05), (0, -1.9, .8)): cloud.rings([[(x + r * math.sin(T2 * j / 16), y + r * math.cos(T2 * j / 16), z) for j in range(16)] for z in (-.6, .55)])
    A("ruyi", cloud.part(at=[at(*[r4(c) for c in polar(25.9, Q * s, p[1] + POD - 1.6)], Q * s) for p in pods for s in range(4)]), about="ruyi clouds, for a wish granted, on every side of every pod")
    circle = lambda r, z: [(r * math.sin(T2 * j / 32 + T2 / 8), r * math.cos(T2 * j / 32 + T2 / 8), z) for j in range(32)]; square = lambda h, z: [(h * max(-1, min(1, 1.4142 * math.sin(T2 * j / 32 + T2 / 8))), h * max(-1, min(1, 1.4142 * math.cos(T2 * j / 32 + T2 / 8))), z) for j in range(32)]
    A("coins", Mesh().rings([circle(4.6, -.2), circle(4.6, .8), circle(3.9, .8), circle(3.9, .5), square(1.7, .5), square(1.7, .8), square(1.3, .8), square(1.3, -.2)], loop=True).part(at=[at(*[r4(c) for c in polar(23.5, Q * s, FOOT - 2.4)], Q * s) for s in range(4)]), about="THE COINS over the foot, round heaven and square earth")
    # the storeys to look out from, with the ball between
    hv = r4(DECK - 1.2 - VIEW); C = cw(plan(17, 1.8)); E = [i for i, l in lengths(C) if l > 20]
    A("view floor", solid([(17.2, VIEW - .1), (17.2, VIEW)]).part(at=O, walked=True))
    A("view", {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in C]}, "thickness": .3, "height": hv, "interior": True, "openings": [], "faces": {str(i): [{"at": r4((j - 3) * 3.7), "width": 3.3, "sill": .5, "springing": 4.6, "head": FLAT, "glass": True} for j in range(7)] for i in E}, "at": [at(0, VIEW, 0)]}, about="THE VIEW from the 89th storey")
    A("deck", solid([(17.4, DECK - 1.2), (18.4, DECK - .6), (18.4, DECK)]).part(at=O, walked=True), about="the open deck on the 91st storey, 391.8 m up")
    A("deck wall", {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in cw(plan(18.4))]}, "thickness": .3, "height": 1.3, "openings": [], "at": [at(0, DECK, 0)]})
    B = Mesh(); R = 2.75; by = VIEW + 3.6; B.rings([circ(max(.05, R * math.sin(math.pi * i / 16)), by - R * math.cos(math.pi * i / 16), 32) for i in range(17)]); A("ball", B.part(at=O), about="THE BALL: 660 t of steel plates, 5.5 m across, hung to swing against the wind")
    A("ball cables", rails([[sx * (1.9 + e), by, sz * 1.9, sx * (1.9 + e), DECK - 1.2, sz * 1.9] for sx in (-1, 1) for sz in (-1, 1) for e in (0, .25)], .09)); A("ball rail", rails([[*polar(4.6, T2 * i / 24, VIEW + dy), *polar(4.6, T2 * (i + 1) / 24, VIEW + dy)] for dy in (.55, 1.1) for i in range(24)] + [[*polar(4.6, T2 * i / 24, VIEW), *polar(4.6, T2 * i / 24, VIEW + 1.1)] for i in range(24)], .06))
    hd = 4.2; q = cw(plan(14, 1.5)); A("deck room", {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in q]}, "thickness": .3, "height": hd, "interior": True, "openings": [], "faces": {str(i): [{"at": x, "width": 2.4, "sill": 0, "springing": 3.0, "head": FLAT, "glass": x != 0} for x in (-6.5, 0, 6.5)] for i, l in lengths(q) if l > 15}, "at": [at(0, DECK, 0)]}, about="the way out to the deck")
    y = DECK + hd; M = Mesh()
    for a, b, h in ((14.6, 15.4, 10.0), (11.0, 11.6, 12.0), (8.2, 9.0, 14.0), (5.2, 6.4, 8.0)): M.rings([ring(a, y - .1, a * .1), ring(b, y + h, b * .1)]); y += h
    A("crown", M.part(at=O, kind="roof"), about="the storeys up to the 101st, stepping in"); S = Mesh()
    for a, b, h in ((3.4, 2.8, 14), (2.0, 1.6, 16), (1.1, .9, 18), (.5, .1, 0)): h = h or 508 - y; S.rings([circ(a, y - .1, 16), circ(b, y + h, 16)]); S.rings([circ(a + .7, y - .1, 16), circ(a + .7, y + .8, 16)]); y += h
    A("spire", S.part(at=O, kind="roof"), about="THE SPIRE, to 508 m")
    T.elevator([(G, H0 - G), (VIEW, hv), (DECK, hd)], 16.8); T.items("hall sofas", "furniture/sofa", [(x, G, z, d) for x, z, d in ((-14, 0, 90), (14, 0, -90), (-14, 10, 90), (14, 10, -90))])
    order(T, ["plaza"], ["fins", "ruyi", "coins", "ball cables", "ball rail"]); GREEN = ["#5f8f8a", "#527f7c", "#6d9c96", "#3f6664"]
    finish(T, "TAIPEI 101 (C. Y. Lee & Partners, 1999-2004), a bamboo of glass and steel in an earthquake's and the typhoons' way. WELL KNOWN: 508 m, eight pods of eight storeys, the coins, the ruyi, the ball of 660 t, the views at 382 and 391.8 m. ESTIMATED: the widths, the crown. The hall, the 89th storey and the open deck are walked, a lift between. NOT BUILT: the mall.",
           [glass(["lobby glass", "view glass", "deck room glass"], .28, "#a9cdc4", "#8fb8b0"), wall(["foot", "pods", "crown"], GREEN, side="out"), PAVE(["plaza"]), PAVE(["view floor", "deck"], ("#8f9392", "#838786", "#9b9f9e", "#6d7170")), SHAFT, {"parts": ["ball"], "color": "#c9a24a", "accent": "#a9853a", "pat": "metal", "moss": False}, {"parts": ["coins", "ruyi"], "color": "#a9b4b2", "accent": "#8d9997", "pat": "metal", "moss": False}, {"parts": ["pod lips", "foot ledges", "deck wall", "view", "lobby", "deck room"], "color": "#9fb0ac", "accent": "#8a9b97", "pat": "plaster", "moss": False}, STEEL],
           ("#7ba39c", "#6b8f89"), "2004", "Taiwan", height=508)


ALL = {"guggenheim-new-york": guggenheim, "cn-tower": cn_tower, "taipei-101": taipei}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
