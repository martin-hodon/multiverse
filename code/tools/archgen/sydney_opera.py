# THE SYDNEY OPERA HOUSE (Jorn Utzon, 1957-73; Peter Hall and others after 1966; engineers Ove Arup & Partners): on
# Bennelong Point in Sydney Harbour, a PODIUM faced in granite, climbed from the south by the Monumental Steps, and on it
# two halls side by side -- the Concert Hall to the west, the Joan Sutherland Theatre to the east, their axes splayed --
# and the Bennelong restaurant at the south-west, each roofed by SHELLS cut from one sphere (Utzon's "spherical
# solution", 1961: radius 75.2 m). Each hall: four main shells, three opening north to the harbour and rising toward it
# in a row (the tallest, the Concert Hall's, 67 m over the sea), the fourth turned back to back with the tallest toward
# the city, a smaller LOUVRE shell nested in its mouth; SIDE SHELLS close the triangles between the main shells down to
# the podium. Every half-shell is a spherical triangle standing on its pedestal, its ribs great circles fanning from the
# pedestal 3.65 degrees apart up to the ridge, where the surface meets the vertical plane on the hall's axis (Arup: M.
# Lewis, "Roof Cladding of the Sydney Opera House", J. Proc. Roy. Soc. NSW 106, 1973) -- drawn by the engine's
# `sphereshell` part (code/js/arch/sphereshell.js), the corners solved here by code/tools/archgen/spherical.py. The tile lids in
# chevrons of glossy white and matt cream (1,056,006 Hoganas tiles), the precast ribs under them; the mouths closed by
# walls of topaz glass hung from the shells and folded on their mullions, splaying out at the foot; bronze louvres
# between the louvre shells and the shells over them.
#
# SOURCES: the PLAN from OpenStreetMap ((c) OpenStreetMap contributors, ODbL 1.0; code/tools/archgen/osm/sydney-opera-house.json):
# the podium's outline (the building, way 9596872), the upper and lower podium, the Monumental Steps (4645750), the
# broadwalks, the seawall (Port Jackson's shore) and the shells' plans (the roof parts mapped as half-shell triangles:
# their tips, back corners and pedestals); the HEIGHTS from Lewis's western elevation of the Concert Hall (fig. 3, scaled
# by the tallest shell: 54.6 m from its springing, 67 m above the sea), the Joan Sutherland Theatre's at .88 of those (ESTIMATED: B2 ~60 m above the sea, read from photographs from the east and the plans' proportions; no published figure found)
# (its shells' plans are .8 the Concert Hall's), the restaurant's from photographs as they read.
# ESTIMATED: the podium deck's levels (12.4 m over the sea at the springing; the steps' landing 1.2 m under it), the
# rib depths, the glass walls' folds, the louvre shells' size, the interiors' plans.
#     python3 code/tools/archgen/sydney_opera.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add
from geom import clip, area
from osmplan import Site, ATTRIBUTION
from historicism import flight
from spherical import Shell, sheet, rake, drop, R_SYDNEY, unit, add3, sub, mul, dot, cross

D = Doc(); add = D.add
NAME = "sydney-opera-house"
SITE = Site("sydney-opera-house", origin=(-33.8572, 151.2150), yaw=0)
YW, YL, YP = 3.0, 11.2, 12.4      # the broadwalk and forecourt; the steps' landing (the lower podium); the podium deck and the shells' springing
ost = lambda i: [f for f in SITE.features if f.id == i][0]
P2 = lambda pts: [[r4(x), r4(z)] for x, z in pts]

# ---- the ground: the harbour, Bennelong Point inside its seawall, the forecourt to the south ---------------------------
coast = [p for p in ost(15522136).rings[0] if -160 < p[0] < 160 and -170 < p[1] < 200]
LAND = coast + [[124.0, 200.0], [-150.0, 200.0]]
if area(LAND) < 0: LAND = LAND[::-1]
add("harbour", {"type": "box", "width": 480, "length": 440, "height": .5, "at": [[0, -.5, -20, 0]]}, about="Sydney Harbour round the point")
add("point", {"type": "prism", "plan": {"points": P2(LAND)}, "height": YW + .5, "flatRoof": True, "walked": True, "at": [[0, -.5, 0, 0]]},
    about="Bennelong Point inside its seawall (OSM: the shore of Port Jackson): the broadwalk round the podium at the water's edge, "
          "and the forecourt toward the city, as ground")
# (the way in from the city: the site's ground is the sea's level, the forecourt 3 m over it -- Macquarie Street's and
#  Circular Quay's rise, here a broad flight at the land's south end, where the site meets the city)
add("city approach", flight((-13.0, 200.0 + 18 * .5), (0.0, -1.0), 40.0, 0.0, YW, run=.5, rise=r4(YW / 18), railing=False),
    about="the way up from the city's level (the site's ground) to the forecourt: a stand-in for the streets' rise")

# ---- the podium ---------------------------------------------------------------------------------------------------------
OUT = ost(9596872).outer                          # the building's outline: the podium's edge
# (the Monumental Steps: their top edge the outline's south edge, (-53, 61) to (30.8, 80.7); their foot (-57, 78) to (26.7, 97.8))
ST_A, ST_B, ST_F = (-53.0, 61.0), (30.8, 80.7), (26.7, 97.8)
e_st = unit((ST_B[0] - ST_A[0], 0, ST_B[1] - ST_A[1])); E2 = (e_st[0], e_st[2]); N2 = (E2[1], -E2[0])   # along the steps; up them (north)
off = lambda p: (p[0] - ST_A[0]) * N2[0] + (p[1] - ST_A[1]) * N2[1]      # how far north of the steps' top edge
CONC = 12.0                                       # the concourse reaches this far in under the landing
pod_main = clip(OUT, lambda p: off(p) - CONC)
pod_over = clip(clip(OUT, lambda p: CONC - off(p)), lambda p: off(p) + 1.0)
# (the upper podium's edge, where the eight steps come up from the landing: (-16.3, 29.9) to (51.8, 38.0), OSM 9596870)
UP_A, UP_B = (-16.3, 29.9), (51.8, 38.0)
e_up = unit((UP_B[0] - UP_A[0], 0, UP_B[1] - UP_A[1])); NU = (e_up[2], -e_up[0])
offu = lambda p: (p[0] - UP_A[0]) * NU[0] + (p[1] - UP_A[1]) * NU[1]
upper = clip(OUT, lambda p: offu(p))
add("podium", {"type": "prism", "plan": {"points": P2(pod_main)}, "height": r4(YL - YW), "flatRoof": True, "walked": True, "at": [[0, YW, 0, 0]]},
    about="the podium: concrete faced in granite, 183 by 120 m over all on Bennelong Point (OSM's outline of the building)")
add("landing slab", {"type": "prism", "plan": {"points": P2(pod_over)}, "height": 1.0, "flatRoof": True, "walked": True, "at": [[0, r4(YL - 1.0), 0, 0]]},
    about="the landing at the top of the Monumental Steps (the lower podium), its slab over the concourse")
add("upper podium", {"type": "prism", "plan": {"points": P2(upper)}, "height": r4(YP - YL), "flatRoof": True, "walked": True, "at": [[0, YL, 0, 0]]},
    about="the upper podium: the deck round the halls, the shells' springing")
# the concourse under the landing and the top of the steps: Utzon's folded concrete beams under the slab, the podium's face at its back
beam_yaw = math.atan2(N2[0], N2[1]); nb = 20; BL = CONC + .9; LX = (math.cos(beam_yaw), -math.sin(beam_yaw))
# (each beam's section changes along its span, as Utzon's folded beams do: a T -- a deep web under the flange -- over the
#  supports at its ends, opening to a U trough at mid-span; here in three lengths)
BEAM = {"flange": [], "web": [], "trough": [], "trough floor": []}
for i in range(nb):
    t = (i + .5) / nb
    px, pz = ST_A[0] + (ST_B[0] - ST_A[0]) * t + N2[0] * CONC / 2, ST_A[1] + (ST_B[1] - ST_A[1]) * t + N2[1] * CONC / 2
    at = lambda u, lat, y: [r4(px + N2[0] * u + LX[0] * lat), r4(y), r4(pz + N2[1] * u + LX[1] * lat), r4(beam_yaw)]
    BEAM["flange"].append(at(0, 0, YL - 1.3))
    for u in (-BL / 3, BL / 3): BEAM["web"].append(at(u, 0, YL - 2.4))
    for lat in (-.42, .42): BEAM["trough"].append(at(0, lat, YL - 2.2))
    BEAM["trough floor"].append(at(0, 0, YL - 2.4))
add("concourse beams", {"type": "box", "width": 1.1, "length": BL, "height": .32, "at": BEAM["flange"]},
    about="the folded concrete beams spanning the concourse under the landing (the vehicle concourse under the Monumental Steps): the top flange")
add("concourse beam webs", {"type": "box", "width": .35, "length": r4(BL / 3 + .02), "height": 1.12, "at": BEAM["web"]}, about="a T's web at each end")
add("concourse beam troughs", {"type": "box", "width": .26, "length": r4(BL / 3 + .02), "height": .92, "at": BEAM["trough"]}, about="the U trough's sides at mid-span")
add("concourse beam trough floors", {"type": "box", "width": 1.1, "length": r4(BL / 3 + .02), "height": .22, "at": BEAM["trough floor"]})
# the restaurant's own base, up at the deck's level (it stands out over the landing at the south-west: OSM's lower podium wraps round it)
def hull(pts):
    pts = sorted(set(map(tuple, pts)))
    def half_(ps):
        h = []
        for p in ps:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h
    return half_(pts)[:-1] + half_(pts[::-1])[:-1]
RB = hull([(-24.1, 15.5), (-34.2, 56.8), (-16.9, 28.9), (-36.9, 23.5), (-16.3, 40.6), (-44.0, 36.8)])
rc = (sum(p[0] for p in RB) / len(RB), sum(p[1] for p in RB) / len(RB))
RB = [(rc[0] + (x - rc[0]) * 1.12, rc[1] + (z - rc[1]) * 1.12) for x, z in RB]
if area(RB) < 0: RB = RB[::-1]
add("restaurant base", {"type": "prism", "plan": {"points": P2(RB)}, "height": r4(YP - YL), "flatRoof": True, "walked": True, "at": [[0, YL, 0, 0]]},
    about="the Bennelong restaurant's floor, up at the deck's level over the landing")
# the Monumental Steps (OSM 4645750): from the forecourt to the landing, an open flight over the concourse
W_ST = math.dist(ST_A, ST_B); L_ST = abs(off(ST_F))
foot = ((ST_A[0] + ST_B[0]) / 2 - N2[0] * L_ST, (ST_A[1] + ST_B[1]) / 2 - N2[1] * L_ST)
nst = round((YL - YW) / .17)
add("monumental steps", flight(foot, N2, r4(W_ST), YW, YL, run=r4(L_ST / nst), rise=r4((YL - YW) / nst), soffit=.9, railing=False),
    about="the Monumental Steps, 86 m wide (OSM), up from the forecourt to the landing: an open flight over the concourse")
# the eight steps from the landing up to the deck
UL = math.dist(UP_A, UP_B); FL_W = UL - 4          # (from 6 m in from its west end, clear of the restaurant's base, to 2 m past its east end)
fl_mid = (UP_A[0] + e_up[0] * (UL + 8) / 2, UP_A[1] + e_up[2] * (UL + 8) / 2)
fl_foot = (fl_mid[0] - NU[0] * 8 * .4, fl_mid[1] - NU[1] * 8 * .4)
add("upper steps", flight(fl_foot, NU, r4(FL_W), YL, YP, run=.4, rise=r4((YP - YL) / 8), railing=False),
    about="the eight steps from the landing up to the deck round the halls (OSM 9443810)")


# ---- the shells -----------------------------------------------------------------------------------------------------------
def frame(pts):
    """a hall's axis (a least-squares line through its shells' tips and back corners), pointing north: (origin, a, l)"""
    cx = sum(p[0] for p in pts) / len(pts); cz = sum(p[1] for p in pts) / len(pts)
    sxx = sum((p[0] - cx) ** 2 for p in pts); szz = sum((p[1] - cz) ** 2 for p in pts); sxz = sum((p[0] - cx) * (p[1] - cz) for p in pts)
    th = .5 * math.atan2(2 * sxz, sxx - szz); a = (math.cos(th), math.sin(th))
    if a[1] > 0: a = (-a[0], -a[1])
    return (cx, cz), a, (-a[1], a[0])


# (each main shell: its tip, back corner, the two pedestals (OSM plan) and the tip's and back corner's heights over the
#  springing; f: the way its mouth faces, 1 north, -1 south)
CONCERT = [("A4", (0.4, -95.8), (-0.6, -69.0), (23.7, -77.0), (-24.1, -78.7), 30.7, 26.8),
           ("A3", (-0.5, -71.8), (-1.3, -48.4), (26.2, -56.6), (-28.1, -58.6), 40.5, 32.0),
           ("A2", (-1.1, -54.0), (-2.6, -9.6), (23.0, -34.5), (-26.5, -36.3), 54.6, 20.3),
           ("A1", (-4.0, 27.9), (-2.6, -9.6), (11.6, 13.8), (-18.6, 12.8), 28.1, 20.3)]
THEATRE = [("B4", (66.9, -71.8), (58.2, -51.5), (77.5, -50.3), (43.7, -65.6), 30.7, 26.8),
           ("B3", (58.4, -54.4), (52.1, -39.3), (73.6, -35.5), (34.9, -52.9), 40.5, 32.0),
           ("B2", (53.2, -41.8), (39.0, -9.0), (64.8, -22.3), (30.2, -37.5), 54.6, 20.3),
           ("B1", (26.5, 16.6), (39.0, -9.0), (41.1, 8.0), (21.2, 3.0), 28.1, 20.3)]
RESTAURANT = [("C1", (-24.1, 15.5), (-27.7, 30.6), (-16.9, 28.9), (-36.9, 23.5), 14.5, 11.0),
              ("C2", (-34.2, 56.8), (-27.7, 30.6), (-16.3, 40.6), (-44.0, 36.8), 17.5, 11.0)]
GAP = .12           # each half's ridge this far off the axis
SHELLS, GLASS, LOUVRES, MULL, RIBS, TILES, JOINTS = [], [], [], [], [], [], []


class Hall:
    def __init__(self, key, data, hk):
        self.key = key
        self.O, self.a, self.l = frame([p for d in data for p in (d[1], d[2])])
        self.mains = {}
        for nm, tip, rear, p1, p2, ht, hr in data:
            st, sr = self.s(tip), self.s(rear)
            sp = (self.s(p1) + self.s(p2)) / 2; lp = (abs(self.lat(p1)) + abs(self.lat(p2))) / 2
            self.mains[nm] = dict(st=st, sr=sr, sp=sp, lp=lp, ht=ht * hk, hr=hr * hk, face=1 if st > sr else -1)

    def s(self, p): return (p[0] - self.O[0]) * self.a[0] + (p[1] - self.O[1]) * self.a[1]
    def lat(self, p): return (p[0] - self.O[0]) * self.l[0] + (p[1] - self.O[1]) * self.l[1]
    def W(self, s, lat, h):
        return (self.O[0] + s * self.a[0] + lat * self.l[0], YP + h, self.O[1] + s * self.a[1] + lat * self.l[1])
    def out(self, side, up=.6):
        return (self.l[0] * side, up, self.l[1] * side)


def half(H, m, side, rows=7):
    """one half (side +1 or -1) of a main shell"""
    return Shell(pole=H.W(m["sp"], side * m["lp"], 0), a=H.W(m["st"], side * GAP, m["ht"]), b=H.W(m["sr"], side * GAP, m["hr"]),
                 out=H.out(side), rows=rows)


def side_shell(H, top, p_from, p_to, side):
    """a side shell: from the corner where two main shells meet over the axis down to the podium between their pedestals"""
    return Shell(pole=top, a=p_from, b=p_to, out=H.out(side, .25), cut=((0, 1, 0), (0, YP, 0)), rows=6)


def shells_of(H, label, depth, louvre=None, sides=True):
    """the main shells, their side shells and (louvre: the back-to-back pair's name) the louvre shell in the south mouth"""
    made = {}
    for nm, m in H.mains.items():
        for side in (1, -1):
            made[(nm, side)] = half(H, m, side)
    names = list(H.mains)
    # the side shells between each north shell and the next one behind it, and between the back-to-back pair
    for i in range(len(names) - 1 if sides else 0):
        f, b = H.mains[names[i]], H.mains[names[i + 1]]
        for side in (1, -1):
            top = H.W(f["sr"], side * GAP * 2, f["hr"] - .6)
            made[(f"{names[i]}{names[i + 1]} side", side)] = side_shell(H, top, H.W(f["sp"], side * f["lp"], 0), H.W(b["sp"], side * b["lp"], 0), side)
    if louvre:
        m = H.mains[louvre]
        k = .72
        lv = dict(st=m["st"] + (m["sr"] - m["st"]) * .12, sr=m["st"] + (m["sr"] - m["st"]) * .78, sp=m["sp"] + (m["sr"] - m["st"]) * .06,
                  lp=m["lp"] - 1.0, ht=m["ht"] * k, hr=m["hr"] * .55, face=m["face"])
        H.mains[louvre + " louvre"] = lv
        for side in (1, -1): made[(louvre + " louvre", side)] = half(H, lv, side, rows=6)
    return made


CH = Hall("concert hall", CONCERT, 1.0)
TH = Hall("theatre", THEATRE, .88)
RS = Hall("restaurant", RESTAURANT, 1.0)
HALLS = [(CH, shells_of(CH, "the Concert Hall", (1.0, 1.6), louvre="A1")),
         (TH, shells_of(TH, "the Joan Sutherland Theatre", (.9, 1.4), louvre="B1")),
         (RS, shells_of(RS, "the Bennelong restaurant", (.5, .8), sides=False))]   # (the restaurant's two pairs alone: a side shell between them sat inside C2's glazed mouth)
ALL = [s for _, made in HALLS for s in made.values()]
WHO = {"concert hall": "the Concert Hall's", "theatre": "the Joan Sutherland Theatre's", "restaurant": "the Bennelong restaurant's"}
for H, made in HALLS:
    big = max(m["ht"] for m in H.mains.values())
    for (nm, side), sh in made.items():
        sd = "e" if side > 0 else "w"
        dep = (.9, 1.5) if H is not RS else (.45, .7)
        if "side" in nm: dep = (dep[0] * .7, dep[1] * .7)
        base = f"{H.key} {nm} {sd}"
        RIBS.append(add(f"{base} ribs", sh.part("ribs", t=.3, depth=list(dep), channel=.3, cantilever=True),
                        about="the precast ribs under the lids, great circles fanning from the pedestal" if (nm, side) == next(iter(made)) else None))
        TILES.append(add(f"{base} tiles", sh.part("tiles", t=.3, crease=.05),
                         about=f"{WHO[H.key]} shell {nm}: a spherical triangle cut from the sphere of {R_SYDNEY} m, its tile lids in chevrons" if (nm, side) == next(iter(made)) else None))
        JOINTS.append(add(f"{base} lid borders", sh.part("joints", crease=.05, border=.12, lift=.035),
                          about="the matt cream border tiles framing each lid, along every rib from the pedestal to the ridge" if (nm, side) == next(iter(made)) else None))
    SHELLS.append((H, made))

# ---- pedestals --------------------------------------------------------------------------------------------------------------
peds = []
for H, made in SHELLS:
    for nm, m in H.mains.items():
        if "louvre" in nm: continue
        for side in (1, -1):
            x, y, z = H.W(m["sp"], side * m["lp"], 0)
            peds.append([r4(x), r4(YP - .6), r4(z), r4(math.atan2(-H.a[1], H.a[0]))])
add("pedestals", {"type": "box", "width": 2.4, "length": 3.2, "height": 1.0, "at": peds}, about="the pedestals the half-shells spring from")


# ---- the glass walls and the louvres ------------------------------------------------------------------------------------------
def mouth(H, made, nm, n=14, inset=.9, back=0.0):
    """the edge of a main shell's mouth, west pedestal over the tip to the east pedestal, `inset` in under the lids and
    `back` m in from the edge"""
    w, e = made[(nm, -1)], made[(nm, 1)]
    return w.edge_in("a", n, back, inset) + e.edge_in("a", n, back, inset)[::-1][1:]


def hang(pts, others, floor, face, fold=.5, door=None):
    """a glass wall hung from the points down to the first shell under them or the floor, folded: every other foot
    pushed out `fold` m toward `face` (the way the mouth looks) -- splayed; `door` (i0, i1, h): its foot raised h over
    the floor between those columns"""
    top, bot = [], []
    for i, p in enumerate(pts):
        y = drop((p[0], p[1] - .05, p[2]), others, floor, tol=.04)
        if y is None or y > p[1] - .3: y = p[1] - .3
        k = fold if i % 2 else 0.0
        if door and door[0] <= i <= door[1] and y <= floor + .01: y = floor + door[2]
        top.append(p); bot.append((p[0] + face[0] * k, y, p[2] + face[2] * k))
    return top, bot


def glass_mesh(top, bot, t=.06):
    return sheet([top, bot], t, normal=None)


def fins(top, bot, w=.12, d=.35, face=(0, 0, 1)):
    V, F = [], []
    for i, (p, q) in enumerate(zip(top, bot)):
        if i in (0, len(top) - 1): continue
        side = unit(cross(sub(q, p), face)) if abs(dot(unit(sub(q, p)), face)) < .99 else (1, 0, 0)
        a = [add3(p, mul(side, -w / 2)), add3(p, mul(side, w / 2))]; b = [add3(q, mul(side, -w / 2)), add3(q, mul(side, w / 2))]
        v, f = sheet([a, b], d, normal=mul(face, -1))
        o = len(V) // 3; V += v; F += [x + o for x in f]
    return V, F


def mesh_part(V, F, **kw): return {"type": "mesh", "verts": V, "faces": F, **kw}


gl_V, gl_F, mu_V, mu_F, lv_V, lv_F = [], [], [], [], [], []
def put(VV, FF, v, f):
    o = len(VV) // 3; VV += v; FF += [x + o for x in f]

for H, made in SHELLS:
    for nm, m in H.mains.items():
        face = (H.a[0] * m["face"], 0, H.a[1] * m["face"])
        others = [s for k, s in made.items() if k[0] != nm]
        back = [s for k, s in made.items() if k[0] == nm]
        if f"{nm} louvre" in H.mains:
            # the mouth over the louvre shell: bronze louvres hung from the shell's mouth down to the louvre shell
            pts = mouth(H, made, nm, n=24)
            top, bot = hang(pts, [made[(nm + " louvre", 1)], made[(nm + " louvre", -1)]], YP, face, fold=0)
            for i in range(1, len(top) - 1):
                p, q = top[i], bot[i]
                if p[1] - q[1] < .4: continue
                side = unit(cross(sub(q, p), face))
                a = [add3(p, mul(side, -.03)), add3(p, mul(side, .03))]; b = [add3(q, mul(side, -.03)), add3(q, mul(side, .03))]
                put(lv_V, lv_F, *sheet([a, b], .7, normal=mul(face, -1)))
            continue
        pts = mouth(H, made, nm, n=14 if H is not RS else 8, inset=1.2, back=(2.2 if H is not RS else 1.2) if m["face"] < 0 or nm in ("A4", "B4", "C1") else 0.0)
        door = None
        if "louvre" in nm or (H is RS):
            mid = len(pts) // 2; door = (mid - 2, mid + 2, 2.7) if H is not RS else (mid - 1, mid + 1, 2.4)
        top, bot = hang(pts, others if H is not RS else [], YP, face, fold=.6 if H is not RS else .3, door=door)   # (the restaurant's walls down to its floor, the other pair's back inside them)
        put(gl_V, gl_F, *glass_mesh(top, bot))
        put(mu_V, mu_F, *fins(top, bot, face=face))

GLASS.append(add("glass walls", mesh_part(gl_V, gl_F, kind="glass"),
                 about="the walls of topaz glass in the shells' mouths, hung from the shells down to the podium or to the shell in front, folded and splayed at the foot"))
MULL.append(add("glass mullions", mesh_part(mu_V, mu_F), about="the glass walls' mullions at their folds"))
LOUVRES.append(add("louvres", mesh_part(lv_V, lv_F), about="the bronze louvres between the louvre shells and the shells over them, toward the city"))

# ---- the Concert Hall inside: the auditorium in brush box, the organ, the rings over the stage --------------------------------
# (in the hall's frame: s north along its axis from the frame's origin, lat east across it; the stage at the north end of the
#  stalls under the tallest shell, the Grand Organ over the choir behind it on the north wall, the stalls raked up south to the
#  back under the shells' meeting; a ceiling of white birch vaulted over all at 13-22 m; the corridors between the hall's walls
#  and the side shells lead from the southern foyer (under the louvre shell, its glass doors on the deck) to the northern foyer
#  under the glass walls)
H = CH
HY = math.atan2(-H.l[1], H.l[0])                   # a box's yaw: its width across the hall
HW = lambda s, lat, y: (H.W(s, lat, 0)[0], y, H.W(s, lat, 0)[2])
def hall_at(s, lat, y): x, _, z = H.W(s, lat, 0); return [r4(x), r4(y), r4(z), r4(HY)]
S0, S1, HL, WH, CRN = -20.0, 12.0, 13.0, 13.0, 22.0      # the hall's south and north walls, its half-width, wall height, the ceiling's crown (over the deck)
STAGE0, STAGE1, SH = 0.0, 7.0, 1.0
# the stalls: rows a metre deep, 0.42 up each, from the stage's edge south to the back wall
NR = 17; RR = .42; ST0 = STAGE0 - 2.6      # (the stalls' front: a cross aisle 2.6 m wide before the platform, the side doors on it)
add("hall floor", {"type": "box", "width": 2 * HL, "length": S1 - S0, "height": .05, "walked": True, "at": [hall_at((S0 + S1) / 2, 0, YP)]},
    about="the hall's floor of brush box over the podium's deck")
prof = [(0.0, YP)] + [pt for k in range(NR) for pt in ((k * 1.0, YP + RR * (k + 1)), ((k + 1) * 1.0, YP + RR * (k + 1)))]
v, f = rake(prof, -HL + .5, HL - .5, lambda u, y, w: HW(ST0 - u, w, y))
add("stalls", mesh_part(v, f, walked=True), about="the Concert Hall's stalls, raked up from the stage to the back wall in brush box")
# the seats on each row: three blocks, the aisles between them and at the walls kept clear
seat_rows = []
for k in range(NR):
    s_ = ST0 - k * 1.0 - .78     # (the seat at the back of its row, 0.6 m clear in front of it to walk along to the aisles)
    for lat in (-8.3, 0.0, 8.3): seat_rows.append((lat, hall_at(s_, lat, YP + RR * (k + 1))))
add("stalls seats", {"type": "box", "width": 5.6, "length": .4, "height": .45, "at": [p for lat, p in seat_rows if lat]}, about="the seats, in red")
add("stalls seats middle", {"type": "box", "width": 9.0, "length": .4, "height": .45, "at": [p for lat, p in seat_rows if not lat]})
add("stage", {"type": "box", "width": 20.0, "length": STAGE1 - STAGE0, "height": SH, "walked": True, "at": [hall_at((STAGE0 + STAGE1) / 2, 0, YP)]},
    about="the platform, 1 m up, in brush box")
add("stage steps", {"type": "box", "width": 20.0, "length": .4, "height": .5, "walked": True, "at": [hall_at(STAGE0 - .2, 0, YP)]})
# the choir behind the platform, four rows up to the organ's foot
prof = [(0.0, YP)] + [pt for k in range(4) for pt in ((k * 1.0, YP + SH + .45 * (k + 1)), ((k + 1) * 1.0, YP + SH + .45 * (k + 1)))]
v, f = rake(prof, -10.0, 10.0, lambda u, y, w: HW(STAGE1 + u, w, y))
add("choir", mesh_part(v, f, walked=True, at=[[0, 0, 0, 0]]), about="the choir stalls behind the platform, under the organ")
for nm in ("stalls",): pass
# the walls of brush box, doors in the side walls at the deck (to the corridors) and the north wall (to the northern foyer)
def wall_hall(name, a, b, doors, about=None):
    (s0, l0), (s1, l1) = a, b
    A, B = HW(s0, l0, 0), HW(s1, l1, 0)
    L = math.dist((A[0], A[2]), (B[0], B[2])); dx, dz = (B[0] - A[0]) / L, (B[2] - A[2]) / L
    yaw = math.atan2(-dz, dx); t = .5
    mx, mz = (A[0] + B[0]) / 2 + t / 2 * math.sin(yaw), (A[2] + B[2]) / 2 + t / 2 * math.cos(yaw)
    ops = [{"at": r4(d), "width": 2.4, "sill": 0, "springing": 2.8, "head": {"profile": "flat"}, "glass": False} for d in doors]
    return add(name, {"type": "wall", "width": r4(L), "height": WH + .4, "thickness": t, "glass": False, "openings": ops,
                      "at": [[r4(mx), YP, r4(mz), r4(yaw)]]}, about=about)
mid_s = (S0 + S1) / 2
WALLS = [wall_hall("hall wall east", (S0, HL), (S1, HL), [ST0 + 1.3 - S0, 10.0 - S0], about="the Concert Hall's walls, brush box inside"),
         wall_hall("hall wall west", (S1, -HL), (S0, -HL), [S1 - (ST0 + 1.3), S1 - 10.0]),
         wall_hall("hall wall north", (S1, HL), (S1, -HL), [HL - 11.6, HL + 11.6]),
         wall_hall("hall wall south", (S0, -HL), (S0, HL), [])]
# the ceiling: a vault of white birch from the walls' tops to the crown, thin
rows_ = []
for i in range(13):
    s_ = S0 - .3 + (S1 - S0 + .6) * i / 12
    rows_.append([HW(s_, lat, YP + WH + (CRN - WH) * (1 - (lat / (HL + .3)) ** 2)) for lat in [-(HL + .3) + 2 * (HL + .3) * j / 12 for j in range(13)]])
v, f = sheet(rows_, .25, normal=(0, -1, 0))
CEIL = add("hall ceiling", mesh_part(v, f, flatRoof=True), about="the ceiling vaulted over the hall in white birch")
# the vault's two ends closed in brush box from the walls' tops up under the ceiling (the organ's crown in the north one)
def end_wall(name, s_, about=None):
    lats = [-(HL + .3) + 2 * (HL + .3) * j / 12 for j in range(13)]
    poly = [(l, YP + WH + .1) for l in (lats[-1], lats[0])] + [(l, ceil_y(l) + .2) for l in lats]   # (the bottom right to left, then the top)
    pts = [HW(s_ + ds, l, y) for ds in (-.25, .25) for l, y in poly]; n = len(poly)
    cx = [sum(p[i] for p in pts) / len(pts) for i in range(3)]
    faces = []
    def tri(a, b, c):
        A, B, Cc = pts[a], pts[b], pts[c]
        u = [B[i] - A[i] for i in range(3)]; w = [Cc[i] - A[i] for i in range(3)]
        nn = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]
        g = [(A[i] + B[i] + Cc[i]) / 3 - cx[i] for i in range(3)]
        faces.extend((a, b, c) if sum(nn[i] * g[i] for i in range(3)) >= 0 else (a, c, b))
    for i in range(1, n - 1): tri(0, i, i + 1); tri(n, n + i, n + i + 1)
    for i in range(n): k = (i + 1) % n; tri(i, k, n + k); tri(i, n + k, n + i)
    return add(name, mesh_part([r4(c) for p in pts for c in p], faces, flatRoof=True), about=about)
ceil_y = lambda lat: YP + WH + (CRN - WH) * (1 - (lat / (HL + .3)) ** 2)
ENDS = [end_wall("hall end north", S1, about="the vault's ends closed in brush box up to the ceiling"), end_wall("hall end south", S0)]
# the Grand Organ: its case over the choir on the north wall, its pipes in towers, its crown up into the vault's end
org_y0 = YP + SH + 1.8 + .2
add("organ case", {"type": "box", "width": 17.0, "length": 1.6, "height": 11.0, "flatRoof": True, "at": [hall_at(S1 - .8 - .25, 0, org_y0)]},
    about="the Grand Organ (Ron Sharp, 1969-79: 10,154 pipes, the largest mechanical-action organ in the world), its case on the north wall")
pipes = {}
for j in range(-16, 17):
    lat = j * .48; tower = abs(j) in (3, 4, 10, 11, 16)
    hgt = 9.5 if tower else (6.0 + 2.5 * math.cos(j * .4) ** 2)
    pipes.setdefault(round(hgt, 1), []).append(hall_at(S1 - 1.85, lat, org_y0 + .6))
add("organ crown", {"type": "box", "width": 11.0, "length": 1.4, "height": 5.6, "flatRoof": True, "at": [hall_at(S1 - .8 - .25 + .1, 0, org_y0 + 11.0)]},
    about="the organ case's upper storey, up into the end of the vault")
for j in range(-10, 11):
    hgt = round(3.2 + 1.6 * math.cos(j * .3) ** 2 + (.8 if abs(j) in (2, 7) else 0), 1)
    pipes.setdefault(hgt, []).append(hall_at(S1 - 1.65, j * .48, org_y0 + 11.3))
for k, (hgt, pl) in enumerate(sorted(pipes.items())):
    add(f"organ pipes {k + 1}", {"type": "column", "radius": .19, "height": hgt, "sides": 8, "at": pl}, about="the organ's front pipes, in towers" if k == 0 else None)
# the acoustic rings over the platform (the perspex "clouds" of 1973), hung from the ceiling on rods
ring_at = [hall_at(STAGE0 + 1.2 + 2.3 * (i // 6), -8.0 + 3.2 * (i % 6), YP + 11.5) for i in range(18)]
add("acoustic rings", {"type": "sweep", "path": [[r4(1.25 * math.cos(2 * math.pi * k / 10)), r4(1.25 * math.sin(2 * math.pi * k / 10))] for k in range(10)],
                       "closed": True, "profile": [[r4(.22 * math.cos(math.pi / 2 + 2 * math.pi * k / 5)), r4(.22 * math.sin(math.pi / 2 + 2 * math.pi * k / 5))] for k in range(5)],
                       "step": .78, "round": True, "at": ring_at}, about="the eighteen acoustic rings over the platform")
ceil_y = lambda lat: YP + WH + (CRN - WH) * (1 - (lat / (HL + .3)) ** 2)
rods = {}
for i, p in enumerate(ring_at):
    for o in (1.25, -1.25):
        lat = -8.0 + 3.2 * (i % 6) + o; rods.setdefault(round(lat, 2), []).append([r4(p[0] + o * H.l[0]), r4(YP + 11.5), r4(p[2] + o * H.l[1]), 0])
for k, (al, pl) in enumerate(sorted(rods.items())):
    add(f"ring rods {k + 1}", {"type": "column", "radius": .03, "height": r4(ceil_y(al) - (YP + 11.5) + .15), "sides": 4, "at": pl},
        about="the rods the rings hang on" if k == 0 else None)
INTERIOR = ["hall floor", "stalls", "stage", "stage steps", "choir"] + WALLS + ENDS

TOP = max(s.point(f / 8, 1.0)[1] for s in ALL for f in range(9))
D.first(["harbour", "point", "podium", "landing slab", "upper podium", "restaurant base"])
D.build.remove("acoustic rings"); D.build.insert(max(D.build.index(n) for n in D.build if n.startswith("ring rods")) + 1, "acoustic rings")
D.build.remove("pedestals"); D.build.insert(D.build.index("upper steps") + 1, "pedestals")
D.write(f"assets/architecture/{NAME}.json", "Sydney Opera House",
        "THE SYDNEY OPERA HOUSE (Jorn Utzon, 1957-73): on Bennelong Point, a podium faced in granite climbed by the Monumental "
        "Steps, and on it the Concert Hall and the Joan Sutherland Theatre side by side and the Bennelong restaurant, roofed by "
        "shells cut from one sphere of 75.2 m -- each half-shell a spherical triangle of great-circle ribs fanning from its "
        "pedestal -- the tallest %.0f m over the harbour, tiled in chevrons of white and cream, their mouths closed by folded "
        "walls of topaz glass. Plan from OpenStreetMap, %s. (code/tools/archgen/sydney_opera.py)" % (TOP, ATTRIBUTION),
        era="1957-1973", region="Australia")
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Sydney Opera House", "building": f"architecture/{NAME}",
    "_about": "The Sydney Opera House (code/tools/archgen/sydney_opera.py): the tile lids in chevrons of glossy white and matt cream, the ribs' cream concrete, the topaz glass, the podium's granite, the harbour's water.",
    "stone": {"color": "#b48a78", "accent": "#9c7462", "pat": "ashlar"},
    "rules": [
        {"parts": ["harbour"], "color": "#2f6f8a", "accent": "#285f77", "pat": "plaster", "_about": "the harbour's water"},
        {"parts": GLASS, "pattern": "materials/curtain wall", "palette": "sydney-topaz", "moss": False, "_about": "the topaz glass, light and reflective (the harbour and sky in it)"},
        {"parts": MULL + LOUVRES, "color": "#5a4632", "accent": "#463626", "pat": "plaster", "moss": False, "_about": "the bronze of the mullions and the louvres"},
        {"parts": TILES, "color": "#f4f2ec", "accent": "#ebe7dc", "pat": "plain", "moss": False, "_about": "the lids' glossy white tiles (their chevrons too fine to read at the building's scale: the lids read plain white between the borders)"},
        {"parts": JOINTS, "color": "#d9ccad", "accent": "#cfc19f", "pat": "plain", "moss": False, "_about": "the matt cream border tiles along the lid joints"},
        {"parts": RIBS, "color": "#e6dccb", "accent": "#d4c8b2", "pat": "plaster", "moss": False, "_about": "the precast ribs' cream concrete"},
        {"parts": ["stalls seats", "stalls seats middle"], "color": "#8e2a2a", "accent": "#6e1e1e", "pat": "plaster", "moss": False, "_about": "the seats' red"},
        {"parts": ["hall ceiling"], "pattern": "timber/panelling", "palette": "birch", "moss": False, "_about": "the white birch of the ceiling"},
        {"parts": ["organ case", "organ crown"], "pattern": "timber/panelling", "palette": "kapell-wood", "moss": False, "_about": "the organ's case"},
        {"parts": [n for n in D.parts if n.startswith("organ pipes")], "pattern": "materials/metal", "moss": False, "_about": "the organ's tin pipes"},
        {"parts": ["acoustic rings"] + [n for n in D.parts if n.startswith("ring rods")], "color": "#d9e2e4", "accent": "#b8c4c8", "pat": "plaster", "moss": False, "_about": "the rings' clear perspex, the rods"},
        {"parts": INTERIOR, "pattern": "timber/boards", "palette": "kintai-wood", "moss": False, "_about": "the brush box of the hall's floor, platform, stalls and walls"},
        {"parts": ["concourse beams", "concourse beam webs", "concourse beam troughs", "concourse beam trough floors", "landing slab"], "surface": "ceiling", "color": "#d8d0c0", "accent": "#c4baa8", "pat": "plaster", "moss": False, "_about": "the concourse's off-form concrete overhead"},
        {"parts": ["concourse beams", "concourse beam webs", "concourse beam troughs", "concourse beam trough floors"], "color": "#d8d0c0", "accent": "#c4baa8", "pat": "plaster", "moss": False, "_about": "the folded beams' concrete"},
        {"parts": ["point"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite", "_about": "the forecourt's and the broadwalk's paving"},
        {"parts": ["point"], "color": "#a89a86", "accent": "#94877a", "pat": "ashlar", "_about": "the seawall's sandstone"},
        {"parts": ["monumental steps", "upper steps", "city approach"], "surface": "floor", "color": "#e2cec5", "accent": "#d6c0b6", "pat": "plain", "moss": False, "_about": "the treads, pale in the sun"},
        {"parts": ["monumental steps", "upper steps", "city approach"], "surface": "wall", "color": "#94766c", "accent": "#86685f", "pat": "plain", "moss": False, "_about": "the risers, in the shade of the nosings"},
        {"surface": "floor", "pattern": "floors/flagstones", "palette": "granite-rose", "_about": "the podium's and the steps' paving of pink granite"},
        {"pattern": "stone/ashlar", "palette": "granite-rose", "moss": False, "_about": "the podium's facing: precast panels of pink Tarana granite aggregate"}]})
print(NAME, "top %.1f" % TOP, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
