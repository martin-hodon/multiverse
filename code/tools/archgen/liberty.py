# THE STATUE OF LIBERTY (Liberty Enlightening the World), Liberty Island, New York Harbor -- Frederic Auguste Bartholdi,
# its iron frame by Gustave Eiffel, dedicated 28 October 1886; on Richard Morris Hunt's granite pedestal, inside the star
# of Fort Wood (1807-1811).
# REBUILT 2026-12-22 (arch pass): the copper figure drawn in lofts at its true size (figure.py, portrait.py), hollow and
# walked up inside; the pedestal hollow with its floors and a lift; the fort, the island and its buildings on the survey.
# SOURCED (NPS "Statue Statistics", Wikipedia "Statue of Liberty"): heel to top of head 33.86 m (111 ft 1 in); base to
# torch 46.05 m (151 ft 1 in); ground to torch 93 m (305 ft 1 in); the pedestal 27.13 m (89 ft) on a foundation 19.81 m
# (65 ft) from the ground: its top at 46.94 m; head chin to cranium 5.26 m, ear to ear 3.05 m; right arm 12.8 m; hand
# 5.0 m; tablet 7.19 x 4.14 x 0.61 m, inscribed JULY IV MDCCLXXVI; the pedestal a truncated pyramid 19 m square at its
# foot and 12 m at its top, faced with Stony Creek granite, with Doric portals, a balcony on each side framed by pillars
# and ten discs on each face (meant for the states' arms, never put up), an observation level near its top under the
# statue; the foundation 27.7 m square at its foot, 20.3 m at its top (91 and 66.6 ft); Fort Wood an eleven-pointed
# star; the statue and the pedestal facing south-east, to the Narrows; she strides forward over a broken shackle and
# chain, half hidden by her robe, the right heel raised; the torch's flame gilded (1986); two spiral stairs interleaved
# (a double helix) up the central pylon to the crown, 25 windows in its band, its seven rays; the lift in the pedestal;
# the Statue of Liberty Museum (2019) by the flagpole plaza, its roof a sloping planted meadow.
# OSM (c) OpenStreetMap contributors, ODbL 1.0 (code/tools/archgen/osm/statue-of-liberty.json): the island's shore, Fort Wood's
# star (its outline as mapped; the pedestal set on the middle the star's points were fitted to), the lawns and gardens,
# the museum's, the cafe's, the pavilions' and the service buildings' footprints and heights, the ferry pier and its
# canopy, the flagpole (25 m).
# ESTIMATED: the facing (bearing 145 degrees, the star's axis through a point); the fort's walls 7 m; the pedestal's
# stages (base, die with the portals, the disc band, the loggia, the cornice, the attic) and their heights; the lobby and
# the passage from the sally port; the floors inside the pedestal and the lift's stops; the figure's proportions between
# the sourced ones (the drapery, the arms' line, the tablet's lean, the crown's band and the rays' lean); the stairs in
# the figure (the double helix 2.0 m round, to the shoulders; one narrow spiral up the neck to the crown's platform);
# the museum's height and its roof's fall.
# NOT BUILT: the inside of the museum and the other buildings; the torch's balcony door and ladder; the copper's
# rivets and the saddles of Eiffel's secondary frame (four pylon posts and their ties drawn); the island's walks as
# lines (the paving is the island's top, the lawns laid on it); the gates and fences.
# Frame: the statue on the origin facing +z (south-east), y up from the island's ground; the sea at -1.6.
#     python3 code/tools/archgen/liberty.py
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, blob_loft, plant
from figure import Figure, folds, chain, surface, section_at
from portrait import portrait_head
from stairs import double_helix, flight_foot
from curtain import offset
from osmplan import Site, ATTRIBUTION

NAME = "statue-of-liberty"
D = Doc(); A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
P_ = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
pts_ = lambda P: [[r4(x), r4(z)] for x, z in P]
SEA = -1.6

def ccw(P):
    """the plan ordered as planPoints keeps it (outside on the right of every edge: its x0 z1 - x1 z0 sum negative)"""
    s = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    return list(P) if s < 0 else list(reversed(P))

def dedupe(P, d=1.0):
    out = []
    for p in P:
        if not out or math.dist(p, out[-1]) >= d: out.append(p)
    if len(out) > 2 and math.dist(out[0], out[-1]) < d: out.pop()
    return out

# ================================================================ THE SURVEY
OSM = Site(NAME, origin=(40.6892492, -74.0445206), yaw=35.0)        # (the fort's fitted middle; +z the statue's facing, bearing 145)
osm = {f.id: f for f in OSM.features}

# ================================================================ THE SEA AND THE ISLAND
ISLAND = ccw(dedupe(OSM.outline(name="Liberty Island"), .8))
xs = [p[0] for p in ISLAND]; zs = [p[1] for p in ISLAND]
SX0, SX1, SZ0, SZ1 = min(xs) - 70, max(xs) + 70, min(zs) - 70, max(zs) + 70
A("sea", box(SX1 - SX0, SZ1 - SZ0, .3, [P_((SX0 + SX1) / 2, SEA - .3, (SZ0 + SZ1) / 2)]), about="Upper New York Bay round the island")
A("sea floor", box(SX1 - SX0, SZ1 - SZ0, .4, [P_((SX0 + SX1) / 2, SEA - 3.4, (SZ0 + SZ1) / 2)], flatRoof=True))   # (under the opaque sea: no floor to walk, as the Pharos's)
A("island", {"type": "prism", "plan": {"points": pts_(ISLAND)}, "height": r4(-SEA + 2.4), "walked": True, "at": [P_(0, SEA - 2.4, 0)]},
  about="LIBERTY ISLAND (5.9 ha) inside its granite seawall, its top the paved walks and plazas (the shore from OSM)")
lawns = [f for f in OSM.features if f.closed and (f.tags.get("landuse") == "grass" or f.tags.get("leisure") == "garden") and f.area > 20]
for k, f in enumerate(sorted(lawns, key=lambda f: -f.area)):
    P = ccw(dedupe(f.outer, .6))
    if len(P) < 3: continue
    A(f"lawn {k + 1}", {"type": "prism", "plan": {"points": pts_(P)}, "height": .06, "flatRoof": True, "at": [P_(0, 0, 0)]},
      about="the LAWNS and the gardens beds between the walks (OSM)" if k == 0 else None)
LAWNS = [n for n in D.parts if n.startswith("lawn ")]

# the buildings on the island: OSM footprints and heights (a height of 0 on the map: a one-storey building's)
BLD = [(32965685, "crown cafe", 4.5), (279394296, "gift pavilion", 6.0), (32965687, "information center", 6.0), (253854783, "generator building", 9.0),
       (888758634, "screening building", 4.0), (32965688, "service building", 4.0), (112275343, "service shed", 4.0), (888758629, "service shed 2", 4.0),
       (576013781, "kiosk", 3.5), (1251842918, "kiosk 2", 3.5), (576014904, "ice cream kiosk", 3.0)]
for fid, nm, h0 in BLD:
    f = osm[fid]; h = f.height() or h0
    A(nm, {"type": "prism", "plan": {"points": pts_(ccw(dedupe(f.outer, .5)))}, "height": r4(h if h > 0 else h0), "at": [P_(0, 0, 0)]},
      about={"crown cafe": "the CROWN CAFE, the pavilions and the service buildings: their OSM footprints and heights, plain masses"}.get(nm))
# THE STATUE OF LIBERTY MUSEUM (FXCollaborative, opened 16 May 2019): a low granite and glass hall whose roof is a meadow
# sloping up from the plaza to an overlook toward the statue -- walked up from the plaza
mus = osm[888758560]
MP = ccw(dedupe(mus.outer, .6)); mc = mus.centre
MPl = [(x - mc[0], z - mc[1]) for x, z in MP]
mzs = [z for x, z in MPl]
MUS_LO, MUS_HI = .3, 8.0
slope_z = (MUS_HI - MUS_LO) / (max(mzs) - min(mzs))
A("museum", {"type": "prism", "plan": {"points": pts_(MPl)}, "height": r4(MUS_LO - slope_z * min(mzs)), "slope": [0, r4(slope_z)], "walked": True,
             "at": [P_(mc[0], 0, mc[1])]},
  about="the STATUE OF LIBERTY MUSEUM (2019): its roof a planted meadow rising from the plaza to an overlook toward the statue (OSM footprint; "
        "its height and fall estimated)")
# its glazed front on the high side: a band of glass along the edges that face the statue
glz = []
for i in range(len(MPl)):
    (x0, z0), (x1, z1) = MPl[i], MPl[(i + 1) % len(MPl)]
    L = math.hypot(x1 - x0, z1 - z0)
    nx, nz = -(z1 - z0) / L, (x1 - x0) / L                              # (the outward normal: the outside on the right)
    zm = (z0 + z1) / 2; h = MUS_LO + slope_z * (zm - min(mzs))
    if nz > .5 and L > 4 and h > 3.0:
        glz.append((L, h, (x0 + x1) / 2 + nx * .05, zm + nz * .05, math.atan2(nx, nz)))
for k, (L, h, x, z, yw) in enumerate(glz):
    A(f"museum glazing {k + 1}", box(L - .6, .1, h - 1.0, [P_(mc[0] + x, .2, mc[1] + z, yw)], flatRoof=True),
      about="its glazed front to the statue" if k == 0 else None)
# THE FLAGPOLE in Flagpole Plaza (OSM: 25 m)
fp = OSM.find(man_made="flagpole")[0].outer[0]
A("flagpole", {"type": "column", "radius": .22, "height": 25.0, "sides": 10, "taper": .45, "at": [P_(fp[0], 0, fp[1])]}, about="the FLAGPOLE in Flagpole Plaza, 25 m (OSM)")
A("flagpole base", {"type": "prism", "plan": {"sides": 8, "radius": 1.4}, "height": .6, "at": [P_(fp[0], 0, fp[1])]})
A("flag", box(5.6, .06, 3.4, [P_(fp[0] + 2.75, 21.2, fp[1])], cantilever=True), about="the flag of the United States")
# THE FERRY PIER (OSM: the wooden pier and its canopy), its landing stage down at the water
pier = osm[722541304]; PP = ccw(dedupe(pier.outer, .5))
A("ferry pier", {"type": "prism", "plan": {"points": pts_(PP)}, "height": r4(.2 - SEA + 1.0), "walked": True, "at": [P_(0, SEA - 1.0, 0)]},
  about="the FERRY PIER on the island's west side, its deck of planks (OSM)")
can = osm[576012042].outer
cc = [sum(p[0] for p in can) / len(can), sum(p[1] for p in can) / len(can)]
best = None                                   # (the canopy's long axis: its longest edge)
for i in range(len(can)):
    a, b = can[i], can[(i + 1) % len(can)]
    if best is None or math.dist(a, b) > best[0]: best = (math.dist(a, b), math.atan2(-(b[1] - a[1]), b[0] - a[0]))
cyaw = best[1]
ca, sa = math.cos(cyaw), math.sin(cyaw)
loc = [((p[0] - cc[0]) * ca - (p[1] - cc[1]) * sa, (p[0] - cc[0]) * sa + (p[1] - cc[1]) * ca) for p in can]
CW = max(x for x, z in loc) - min(x for x, z in loc); CL = max(z for x, z in loc) - min(z for x, z in loc)
A("pier canopy posts", {"type": "column", "radius": .14, "height": 4.4, "sides": 8,
                        "at": [P_(cc[0] + u * ca + v * sa, .2, cc[1] - u * sa + v * ca) for u in (-CW / 2 + .6, -CW / 6, CW / 6, CW / 2 - .6) for v in (-CL / 2 + .5, CL / 2 - .5)]})
A("pier canopy", {"type": "roof", "form": "gable", "width": r4(CL), "length": r4(CW), "pitch": 18, "overhang": 0.3, "at": [P_(cc[0], 4.4, cc[1], cyaw + Q)]},
  about="the pier's canopy, its roof of green-painted sheet metal (OSM)")
# the landing stage at the water and the gangway up to the deck (the walk comes onto the island from the boat)
w2 = sorted(PP, key=lambda p: p[0])[:2]                                 # (the pier's end out in the water: its west edge)
far = ((w2[0][0] + w2[1][0]) / 2, (w2[0][1] + w2[1][1]) / 2)
px, pz = far[0] - 4.0, far[1]
A("landing stage", box(10.0, 5.0, .6, [P_(px, SEA - .45, pz)], walked=True), about="the floating landing stage the ferries tie up to")
n_g = math.ceil((.2 - (SEA + .15)) / .17)
A("gangway", {"type": "flight", "width": 2.2, "run": .3, "rise": r4((.2 - (SEA + .15)) / n_g), "base": r4(SEA + .15), "top": .2, "landing": 0,
              "at": [P_(far[0] + .1 - n_g * .3, 0, pz + 1.1, 0)]}, about="the gangway up from the landing stage to the pier's deck")

# ================================================================ FORT WOOD
# the eleven-pointed star of granite walls (1807-1811): its outline as OSM maps it, the walls 7 m with a parapet on
# their outer edge, the inside filled to their top -- the TERRACE round the foundation; the SALLY PORT on the back,
# a passage under the terrace to the LOBBY at the lift; two flights up the outside of the walls beside it
FW, FT_ = 7.0, 3.0
def straighten(P, deg=12.0):
    """the plan without the points where it hardly turns (a traced line's kinks)"""
    P = list(P)
    while True:
        for i in range(len(P)):
            a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]
            t = math.degrees(abs(math.atan2((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]), (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]))))
            if t < deg: P.pop(i); break
        else: return P
STAR = ccw(straighten(dedupe(OSM.outline(name="Statue of Liberty"), 1.0)))
n = len(STAR)
# the face for the sally port: the one facing most nearly back (-z), long enough
faces = []
for i in range(n):
    a, b = STAR[i], STAR[(i + 1) % n]; L = math.dist(a, b)
    nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L                      # (outward: the outside on the right)
    faces.append((i, L, nx, nz, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)))
PORT = min((f for f in faces if f[1] > 5.0 and f[3] < -.9 and f[4][1] < 0),   # (the short flat face on the back, the entrance's: its line in nearest the middle)
           key=lambda f: abs(f[4][0] * f[3] - f[4][1] * f[2]))
pi_, pL, pnx, pnz, PM = PORT
PORT_W, PORT_H = 3.4, 4.2
A("fort wood", {"type": "enclosure", "plan": {"points": pts_(STAR)}, "thickness": FT_, "height": FW, "openings": [],
                "faces": {str(pi_): [{"at": 0, "width": PORT_W, "sill": 0, "springing": r4(PORT_H - PORT_W / 2), "head": {"profile": "semicircular"}, "glass": False}]},
                "at": [P_(0, 0, 0)]},
  about="FORT WOOD (1807-1811): its granite walls in an ELEVEN-POINTED STAR (OSM), 7 m high, the SALLY PORT arched through the back face")
INNER = ccw(offset(STAR, -FT_, True))
# the passage from the sally port in and the lobby round the lift: cut out of the fill, roofed at the terrace's level
din = (-pnx, -pnz); ein = (-din[1], din[0])                              # (in from the port; across it)
PW = PORT_W + 1.0                                                        # (the passage's walls inside the cut)
LOB = 7.0                                                                # (the lobby: 14 m square round the middle, turned to the passage)
def lob(u, v): return (u * ein[0] + v * din[0], u * ein[1] + v * din[1])  # (across, in: v measured from the middle, + toward the port is -v)
p_in = (PM[0] + din[0] * FT_, PM[1] + din[1] * FT_)                     # (the passage's mouth on the walls' inner face)
dist_mid = -(p_in[0] * din[0] + p_in[1] * din[1])                        # (how far the mouth is from the middle, along -din)
off = p_in[0] * ein[0] + p_in[1] * ein[1]                                # (the passage's line across, from the middle)
NOTCH = [lob(off - PW / 2, -dist_mid), lob(off - PW / 2, -LOB), lob(-LOB, -LOB), lob(-LOB, LOB), lob(LOB, LOB), lob(LOB, -LOB),
         lob(off + PW / 2, -LOB), lob(off + PW / 2, -dist_mid)]
# the fill's plan: the inner star with the notch spliced in on the port's face
def proj(p): return (p[0] * din[0] + p[1] * din[1], p[0] * ein[0] + p[1] * ein[1])
k_in = min(range(len(INNER)), key=lambda i: math.dist(((INNER[i][0] + INNER[(i + 1) % len(INNER)][0]) / 2, (INNER[i][1] + INNER[(i + 1) % len(INNER)][1]) / 2), p_in))
na, nb = NOTCH[0], NOTCH[-1]
seq = NOTCH if math.dist(INNER[k_in], na) < math.dist(INNER[k_in], nb) else list(reversed(NOTCH))
FILL = INNER[:k_in + 1] + seq + INNER[k_in + 1:]
FILL = ccw(FILL)
A("fort terrace", {"type": "prism", "plan": {"points": pts_(FILL)}, "height": FW, "walked": True, "at": [P_(0, 0, 0)]},
  about="the fort's inside filled to the walls' top: the TERRACE round the foundation, paved")
SH = (3.0, 3.0)                                                          # the lift shaft's middle (clear of the double helix on the axis)
SHAFT_R, SHAFT_T = 1.72, .14
SHAFT_WELL = {"radius": r4(SHAFT_R + .06), "sides": 12, "at": [SH[0], SH[1]]}
NOTCH_ROOF = ccw(NOTCH)
A("lobby roof", {"type": "prism", "plan": {"points": pts_(NOTCH_ROOF), "well": SHAFT_WELL}, "height": .6, "railing": False, "walked": True, "at": [P_(0, FW - .6, 0)]},
  about="the terrace over the passage and the lobby")
A("lobby", {"type": "enclosure", "plan": {"rect": [2 * LOB - .6, 2 * LOB - .6]}, "thickness": .5, "height": r4(FW - .6), "openings": [], "interior": True,
            "faces": {"2": [{"at": r4(off), "width": PORT_W, "sill": 0, "springing": 3.2, "head": {"profile": "flat"}, "glass": False}]},
            "at": [P_(0, 0, 0, math.atan2(din[0], din[1]))]},
  about="the LOBBY under the foundation, round the lift (the pedestal's entrance hall)")
pl = math.dist(lob(off, -dist_mid - .5), lob(off, -LOB))
for s in (-1, 1):
    m = lob(off + s * (PW / 2 - .25), -(dist_mid + .5 + LOB) / 2)
    A(f"passage wall {'lr'[s > 0]}", box(.5, pl, FW - .6, [P_(m[0], 0, m[1], math.atan2(din[0], din[1]))]),
      about="the PASSAGE from the sally port to the lobby, under the terrace" if s < 0 else None)
# the parapet along the walls' outer edge, broken where the flights come up; the flights beside the port
S_ = math.dist
per = [0.0]
for i in range(n): per.append(per[-1] + S_(STAR[i], STAR[(i + 1) % n]))
def at_s(s):
    s %= per[-1]
    for i in range(n):
        if per[i] <= s <= per[i + 1]:
            t = (s - per[i]) / (per[i + 1] - per[i]); a, b = STAR[i], STAR[(i + 1) % n]
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
FLW, FLR, FLRUN = 2.0, .19, .28
nfl = math.ceil(FW / FLR); FLL = nfl * FLRUN
fl_at, gaps = [], []
for j in (pi_ - 1, pi_ + 1):                                             # (on the faces either side of the port's)
    jj = j % n; a, b = STAR[jj], STAR[(jj + 1) % n]; L = S_(a, b)
    d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); onx, onz = -d[1], d[0]
    # the flight runs along the face toward the port's side, its top at the face's end nearest the port
    if jj == (pi_ - 1) % n: top = b; dirn = d; s_top = per[jj + 1]
    else: top = a; dirn = (-d[0], -d[1]); s_top = per[jj]
    foot = (top[0] - dirn[0] * (FLL + 1.0) + onx * (FLW / 2 + .05), top[1] - dirn[1] * (FLL + 1.0) + onz * (FLW / 2 + .05))
    x, z, yw = flight_foot(foot, dirn, FLW)
    fl_at.append(P_(x, 0, z, yw))
    gaps.append(s_top)
A("fort flights", {"type": "flight", "width": FLW, "run": FLRUN, "rise": r4(FW / nfl), "base": 0, "top": FW, "landing": 1.0, "at": fl_at},
  about="two flights up the outside of the walls beside the sally port, to the terrace")
# (the parapet: an open sweep round the star from one flight's head to the other's, the long way round)
g0, g1 = sorted(gaps)
if (g1 - g0) < per[-1] / 2: s_from, s_to = g1 + 1.6, g0 + per[-1] - 1.6
else: s_from, s_to = g0 + 1.6, g1 - 1.6
mid_pts = []
for i in range(n):
    s = per[i] + (per[-1] if per[i] < s_from else 0)
    if s_from < s < s_to: mid_pts.append((s, STAR[i]))
path = [at_s(s_from)] + [p for _, p in sorted(mid_pts)] + [at_s(s_to)]
path = [p for k, p in enumerate(path) if k == 0 or S_(p, path[k - 1]) > .2]
A("fort parapet", {"type": "sweep", "sharp": True, "step": 30.0, "profile": [[-.6, 0], [0, 0], [0, 1.0], [-.6, 1.0]], "path": [[r4(x), FW, r4(z)] for x, z in path]},
  about="the parapet along the walls' outer edge")
A("fort coping", {"type": "sweep", "closed": True, "sharp": True, "step": 30.0, "profile": [[-.05, -.35], [.25, -.35], [.25, 0], [-.05, 0]], "path": [[r4(x), FW, r4(z)] for x, z in STAR]},
  about="the granite coping along the walls' head")

# ================================================================ THE FOUNDATION (7 -> 19.81 m) AND THE PEDESTAL (to 46.94 m)
# Every stage a SHELL of battered granite (a sweep round the square: open, no floor across the shaft) with the floors
# laid in it: the lift's shaft runs from the lobby to the top through wells in each.
def shell(name, half0, y0, h, t, bat, wash=None, about=None, **kw):
    """a battered wall round a square: `wash` (w, d) its top's outer w metres sloped d down outward, the weathering of a
    ledge the wall above stands back from (rain off, nobody's floor)"""
    hc = half0                                                           # (the path on the outer face's foot, the outside on its right)
    path = [[-hc, y0, -hc], [-hc, y0, hc], [hc, y0, hc], [hc, y0, -hc]]
    top = [[r4(-bat), r4(h - wash[1])], [r4(-bat - wash[0]), r4(h)]] if wash else [[r4(-bat), r4(h)]]
    A(name, {"type": "sweep", "closed": True, "sharp": True, "step": 40.0, "profile": [[r4(-t), 0], [0, 0], *top, [r4(-t), r4(h)]],
             "path": [[r4(c) for c in p] for p in path], **kw}, about=about)
P0 = 19.81                                                               # the foundation's top: the pedestal's foot (65 ft)
PT = 46.94                                                               # the pedestal's top (154 ft)
shell("foundation", 13.85, FW, P0 - .8 - FW, 2.6, 3.4, about="the FOUNDATION of concrete (Charles P. Stone, 1883-84): a truncated pyramid 27.7 m square at its "
      "foot, 20.3 m at its top (91 and 66.6 ft), rising out of the fort's terrace")
A("foundation top", {"type": "prism", "plan": {"rect": [20.9, 20.9], "well": SHAFT_WELL}, "height": .8, "railing": False, "at": [P_(0, P0 - .8, 0)]},
  about="its top, the pedestal's foot: the floor of the pedestal's hall inside, a ledge outside")
# the space inside the foundation: its own floor (the terrace's, at 7 m), reached by the lift -- the old museum's
# the pedestal: base, die (the portals, the disc band), the loggia stage, the cornice, the attic
B0, B1 = P0, 25.0
shell("pedestal base", 9.5, B0, B1 - B0, 3.0, .5, wash=(1.0, .4), about="the PEDESTAL (Richard Morris Hunt, 1884-86; 27.13 m): its battered base of rusticated Stony Creek granite, 19 m square at the foot")
D0, D1 = B1, 36.4
shell("pedestal die", 8.0, D0, D1 - D0, 2.0, .45, about="the DIE, battered, of banded rusticated granite")
YAWS = (0.0, Q, math.pi, -Q)
face = lambda d, y, yw, u=0.0: P_(d * math.sin(yw) + u * math.cos(yw), y, d * math.cos(yw) - u * math.sin(yw), yw)
# THE DORIC PORTALS: on each face a frame of two pilasters and an entablature round a deep doorway with its bronze doors
PO1 = 32.6
A("portal frames", box(6.6, 1.3, PO1 - D0, [face(7.55 + .65 - .6, D0, yw) for yw in YAWS]), about="the DORIC PORTAL on each face: a frame standing out of the die ...")
A("portal pilasters", box(1.0, .4, PO1 - D0 - .5, [face(8.6 + .2 - .6, D0 + .5, yw, u) for yw in YAWS for u in (-2.6, 2.6)]), about="... its Doric pilasters ...")
A("portal pilaster bases", box(1.3, .6, .5, [face(8.6 + .3 - .6, D0, yw, u) for yw in YAWS for u in (-2.6, 2.6)]))
A("portal entablature", box(7.6, 1.9, 1.0, [face(7.55 + .95 - .6, PO1, yw) for yw in YAWS]), about="... the entablature over them, with its triglyph frieze")
A("portal triglyphs", box(.5, .12, .7, [face(9.0 + .06 - .6, PO1 + .15, yw, u) for yw in YAWS for u in (-3.0, -1.5, 0.0, 1.5, 3.0)]))
A("portal cornices", box(8.4, 2.5, .45, [face(7.55 + 1.25 - .6, PO1 + 1.0, yw) for yw in YAWS], flatRoof=True))
A("portal reveals", box(3.6, .5, 6.6, [face(8.6 - .25 - .6, D0 + .6, yw) for yw in YAWS]), about="the doorway's deep reveal")
A("bronze doors", box(3.0, .12, 6.0, [face(8.6 - .45 - .6 + .5 + .06, D0 + .6, yw) for yw in YAWS]), about="the BRONZE DOORS in each portal")
# the band of TEN DISCS on each face over the portal (meant for the arms of the states; never put up)
DISC_Y = 35.0
disc = blob_loft(.12, .74, .74, sides=8)                                # (1.5 m across)
disc["at"] = [face(7.62 + .02, DISC_Y, yw, -6.705 + 1.49 * k) for yw in YAWS for k in range(10)]
A("pedestal discs", disc, about="the band of TEN DISCS on each face (meant to carry the states' arms; never put up)")
A("disc band", box(15.6, .25, 1.8, [face(7.58, DISC_Y - .85, yw) for yw in YAWS], flatRoof=True))
# THE LOGGIA STAGE: the floor, its four corner piers, on each face a balcony framed by the piers with four Doric columns
# in front of a room behind (the observation level of the loggias)
L0 = D1 + .6                                                             # 37.0
A("loggia floor", {"type": "prism", "plan": {"rect": [15.5, 15.5], "well": SHAFT_WELL}, "height": .6, "railing": False, "walked": True,   # (to the balustrades' outer face)
                   "at": [P_(0, D1, 0)]}, about="the LOGGIA's floor, its balconies on all four faces")
LH = 4.6; L1 = L0 + LH
A("loggia piers", box(2.6, 2.6, LH, [P_(sx * 6.35, L0, sz * 6.35) for sx in (-1, 1) for sz in (-1, 1)]), about="the corner PIERS framing each balcony")
A("loggia room", {"type": "enclosure", "plan": {"rect": [11.0, 11.0]}, "thickness": .5, "height": LH, "interior": True, "openings": [],
                  "faces": {str(k): [{"at": 0, "width": 2.4, "sill": 0, "springing": 2.4, "head": {"profile": "semicircular"}, "glass": False},
                                     {"at": -3.0, "width": 1.4, "sill": 0, "springing": 2.6, "head": {"profile": "semicircular"}, "glass": False},
                                     {"at": 3.0, "width": 1.4, "sill": 0, "springing": 2.6, "head": {"profile": "semicircular"}, "glass": False}] for k in range(4)},
                  "at": [P_(0, L0, 0)]},
  about="the room behind the loggias, its arched doors out onto the balconies")
A("loggia columns", {"type": "colonnade", "order": "doric", "count": 4, "spacing": 2.5, "columnR": .38, "height": LH, "sides": 14,
                     "at": [face(7.3, L0, yw) for yw in YAWS]}, about="the four DORIC COLUMNS of each balcony")
bal = []
for yw in YAWS:
    for u in (-4.4, -2.5, 0.0, 2.5, 4.4):
        bal.append(face(7.55, L0, yw, u))
A("loggia balustrades", box(1.6, .35, 1.0, bal), about="the balustrade between the columns")
A("loggia frieze", box(16.0, 16.0, .8, [P_(0, L1 - .8, 0)], flatRoof=True))
# THE CORNICE and the OBSERVATION BALCONY on it round the attic
C1 = L1 + 1.6                                                            # 43.2
A("pedestal cornice", {"type": "prism", "plan": {"rect": [17.4, 17.4], "well": SHAFT_WELL}, "height": r4(C1 - L1), "railing": False, "walked": True,
                       "at": [P_(0, L1, 0)]}, about="the CORNICE, its top the OBSERVATION BALCONY round the attic, under the statue's feet")
A("cornice moulding", box(17.0, 17.0, .5, [P_(0, L1 - .5 + .0, 0)], flatRoof=True))
rail = [face(8.55, C1, yw) for yw in YAWS]
A("balcony railing", box(17.0, .2, 1.1, rail), about="the balcony's railing")
# THE ATTIC: the room round the foot of the stair into the statue, a door onto the balcony on each face
AH = PT - .5 - C1
A("attic", {"type": "enclosure", "plan": {"rect": [12.0, 12.0]}, "thickness": .7, "height": r4(AH), "interior": True, "openings": [],
            "faces": {str(k): [{"at": 0, "width": 1.6, "sill": 0, "springing": 2.5, "head": {"profile": "flat"}, "glass": False}] for k in range(4)},
            "at": [P_(0, C1, 0)]},
  about="the ATTIC, 12 m square under the statue: the room where the stairs into her begin, doors out onto the balcony")
HR = 2.36; HR0 = 1.06                                                     # the double helix: its outer radius, its open core's
A("pedestal top", {"type": "prism", "plan": {"rect": [12.4, 12.4], "well": {"radius": r4(HR + .15), "sides": 24}}, "height": .5, "railing": False, "flatRoof": True,
                   "at": [P_(0, PT - .5, 0)]}, about="the pedestal's top, the statue standing on it (her skin bolted to the iron frame anchored down through it)")
# THE LIFT: one shaft from the lobby to the attic
STOPS = [0.0, FW, P0, L0, C1]
segs = []
for k, y in enumerate(STOPS):
    segs.append((y, y + 3.0, True))
    if k + 1 < len(STOPS): segs.append((y + 3.0, STOPS[k + 1], False))
for k, (ya, yb, dr) in enumerate(segs):
    A("shaft" if k == 0 else f"shaft {k + 1}", {"type": "enclosure", "plan": {"sides": 12, "radius": SHAFT_R}, "thickness": SHAFT_T, "height": r4(yb - ya), "openings": [],
                                                "faces": {"5": [{"at": 0, "width": .8, "sill": 0, "springing": 2.15, "head": {"profile": "flat"}, "glass": False}]} if dr else {},
                                                "at": [P_(SH[0], ya, SH[1])]},
      about="the LIFT's shaft, from the lobby to the attic: it stops at the lobby, the foundation's floor, the pedestal's hall, the loggias and the attic" if k == 0 else None)
A("shaft cap", {"type": "prism", "plan": {"sides": 12, "radius": SHAFT_R}, "height": .2, "flatRoof": True, "at": [P_(SH[0], C1 + 3.0, SH[1])]})
A("elevator", {"type": "marker", "role": "elevator", "at": [P_(SH[0], 0, SH[1], Q)],
               "data": {"ys": [r4(y) for y in STOPS], "door": r4(SHAFT_R * math.cos(math.pi / 12)), "wall": SHAFT_T, "shaft": [-1.2, 1.2, -.8, .8], "speed": 1.5}},
  about="the lift (elevators.js): its doors toward -z on every stop")

# ================================================================ LIBERTY, in lofts (figure.py): design units, 1.8 to the top of her head = 33.86 m
S = 33.86 / 1.8
F = Figure(A, (0.0, PT, 0.0), S)
CANT = {"cantilever": True}
# THE BODY: one skin from the hem to the crown of the head -- the robe, the waist, the bust, the shoulders, the neck and
# the skull (the head's rows from portrait.py) -- hollow, open at its foot over the stair's well. Rows (y, u, v, a, b, n, a2, b2):
# a the half-width to her left (+x), a2 to her right; b to the front, b2 to the back
BODY = [(0.00, 0.0, .012, .295, .272, 2.3, .285, .25), (.05, 0.0, .01, .272, .25, 2.3, .268, .238), (.25, 0.0, .004, .256, .222, 2.3, .256, .222),
        (.50, 0.0, 0.0, .246, .205, 2.3, .25, .206), (.75, 0.0, 0.0, .246, .192, 2.3, .246, .195), (.95, 0.0, 0.0, .25, .186, 2.3, .246, .19),
        (1.05, 0.0, .004, .228, .168, 2.3, .226, .17), (1.15, 0.0, .008, .228, .178, 2.3, .226, .165), (1.27, 0.0, .012, .236, .19, 2.3, .236, .155),
        (1.37, 0.0, .008, .246, .175, 2.4, .246, .15), (1.43, 0.0, 0.0, .24, .15, 2.4, .24, .14), (1.465, 0.0, -.004, .19, .118, 2.3, .19, .118)]
HH = .28                                                                 # the head: chin to cranium 5.26 m
CHIN_Y = 1.8 - HH
HEAD = [(0.0, -.01, .24, .33, .27), (.08, 0, .26, .36, .3), (.16, 0, .28, .38, .33), (.26, 0, .29, .385, .37), (.38, 0, .295, .39, .39),
        (.5, 0, .30, .395, .41), (.62, -.01, .30, .41, .43), (.75, -.03, .295, .40, .44), (.87, -.05, .27, .36, .41), (.95, -.06, .2, .27, .32),
        (1.0, -.065, .06, .08, .08)]
HZ = .045 * HH                                                           # (the chin's anchor forward, so the neck's middle is on the axis)
NN = lambda y: 2.6 if y < .8 else 2.1
NECK = [(-.12, -.045, .25, .26, .27)]
core = list(BODY) + [(CHIN_Y + HH * y, 0.0, HZ + HH * v, HH * a, HH * bf, NN(y), HH * a, HH * bb) for y, v, a, bf, bb in NECK + HEAD]
F.body("liberty", core, sides=40, smooth=2, open="start", shell=True,
       about="LIBERTY ENLIGHTENING THE WORLD: one hollow skin of copper 2.4 mm thick from her robe's hem to the crown of her head (46 m to the torch), "
             "walked up inside")
# the face (portrait.py at monument scale, its skull this skin's): the classical profile -- the straight nose on the
# line of the brow, heavy lids, full closed lips, the strong square chin (after Bartholdi's mother, by tradition)
LIB = {"fw": .92, "jw": .95, "cw": .95, "brow": .04, "brow_y": .6, "eye_y": .5, "eye_set": .012, "nose": (.31, .47, .056, .045), "bridge": .418,
       "mouth_y": .225, "mouth_w": .08, "lips": .022, "chin": (.08, .35, .09, .07), "cheekbone": .02, "ear": None, "hair": None, "rows": HEAD}
face_names = portrait_head(lambda n_, d, about=None: A(n_, d, about), F.world(0.0, CHIN_Y, HZ), HH * S, 0.0, LIB, prefix="face ", core=True,
                           about="the FACE")
F.names += list(face_names)
# (the HEAVY UPPER LIDS of the classical face, half over each eye: drawn here, in portrait.py's frame -- the head's
#  chin, its height -- as its features are)
def mask_front(y, x=0.0):
    for r0, r1 in zip(HEAD, HEAD[1:]):
        if r0[0] <= y <= r1[0]:
            t = (y - r0[0]) / (r1[0] - r0[0])
            v, a, b = (r0[k] * (1 - t) + r1[k] * t for k in (1, 2, 3)); n = NN(y)
            return v + b * (1 - min(1.0, abs(x) / a) ** n) ** (1 / n)
    return HEAD[-1][1]
FL = Figure(lambda n_, d, about=None: A(n_, {**d, "flatRoof": True, "cantilever": True}, about), F.world(0.0, CHIN_Y, HZ), HH * S, prefix="face ")
EZ = mask_front(LIB["eye_y"], .125) - .03 - LIB["eye_set"]
FL.blob("upper lids", [(-.125, LIB["eye_y"] + .02, EZ + .028), (.125, LIB["eye_y"] + .02, EZ + .028)], .078, .024, .03, sides=10,
        about="the heavy upper lids, half over the eyes")
F.names += FL.names
Hd = lambda y, v=0.0, x=0.0: (x * HH, CHIN_Y + y * HH, HZ + v * HH)    # (head units -> design units)
HROWS = [(CHIN_Y + HH * y, 0.0, HZ + HH * v, HH * a, HH * bf, NN(y), HH * a, HH * bb) for y, v, a, bf, bb in HEAD]
# THE HAIR: waved back from a parting over the brow, over the ears, gathered in a knot at the nape, curls falling on it
for s in (-1, 1):
    for k, (t0, y0) in enumerate(((.22, .8), (.42, .74), (.7, .68))):
        pts = []
        for j, (dt, dy) in enumerate(((0, 0), (.45, -.05), (.95, -.12), (1.45, -.2), (1.95, -.24), (2.35, -.24))):
            t = t0 + dt * (1 - .12 * k); y = y0 + dy
            x, z = surface(HROWS, CHIN_Y + y * HH, s * t, .016)   # (on the skin, not through it into the head)
            pts.append((x, CHIN_Y + y * HH, z, .012 if j in (0, 5) else .017))
        F.tube(f"hair wave {'lr'[s > 0]} {k + 1}", pts, sides=8, cantilever=True,
               about="the HAIR parted over the brow, waved back over the temples and the ears to the knot" if (s < 0 and k == 0) else None)
F.blob("hair knot", [Hd(.5, -.44)], .055, .045, .03, sides=12, cantilever=True, about="the knot of hair at the nape")
for s in (-1, 1):
    for k, (dx, L) in enumerate(((.06, .55), (.12, .5))):
        p0 = Hd(.42, -.38, s * dx); p1 = Hd(.12, -.36, s * (dx + .06)); p2 = (s * (.07 + dx * HH * 4), 1.47, -.09 - .01 * k)
        F.tube(f"curls {'lr'[s > 0]} {k + 1}", [(*p0, .012), (*p1, .014), (*p2, .01)], sides=8, cantilever=True,
               about="curls falling on the nape to the shoulders" if (s < 0 and k == 0) else None)
# THE CROWN: the diadem round the brow with its 25 windows, the seven rays
DY0, DY1 = .78, .97
band = []
for k in range(36):
    t = 2 * math.pi * k / 36
    x, z = surface(HROWS, CHIN_Y + DY0 * HH, t, .012)
    band.append(F.world(x, CHIN_Y + DY0 * HH, z))
A("diadem", {"type": "sweep", "closed": True, "step": 1.0, "profile": [[-.15, 0], [.25, 0], [.18, r4((DY1 - DY0) * HH * S)], [-.15, r4((DY1 - DY0) * HH * S)]],
             "path": [[r4(c) for c in p] for p in band], **CANT}, about="the DIADEM round her brow: the band the rays stand on, the 25 windows in its front")
F.names.append("diadem")
BH = (DY1 - DY0) * HH * S                                                # the band's height (1.0 m)
def band_pt(t, out):
    x, z = surface(HROWS, CHIN_Y + DY0 * HH, t, .012)
    wx, wy, wz = F.world(x, CHIN_Y + DY0 * HH, z)
    return wx + out * math.sin(t), wy, wz + out * math.cos(t)
WT = [math.radians(-78 + 156 * k / 24) for k in range(25)]
win = [P_(*(lambda q: (q[0], q[1] + .2 * BH, q[2]))(band_pt(t, .2)), t) for t in WT]
A("crown windows", {"type": "box", "width": .15, "length": .06, "height": r4(.6 * BH), "at": win, **CANT}, about="the crown's 25 WINDOWS, the gemstones of the diadem; "
  "the visitors look out of them from the platform inside the head")
# (the copper frame standing .15 m proud round them: a mullion between each two, a sill and a lintel along the run --
#  the panes so set back in the band)
MT = [math.radians(-78 + 156 * (k - .5) / 24) for k in range(26)]
A("crown mullions", {"type": "box", "width": .11, "length": .22, "height": r4(BH), "at": [P_(*band_pt(t, .3), t) for t in MT], **CANT})
F.names.append("crown mullions")
for nm, y0, h in (("crown sill", 0.0, .2 * BH), ("crown lintel", .8 * BH, .2 * BH)):
    path = [[r4(c) for c in (lambda q: (q[0], q[1] + y0, q[2]))(band_pt(math.radians(-81 + 162 * k / 30), 0.0))] for k in range(31)]
    A(nm, {"type": "sweep", "step": .5, "profile": [[.16, 0], [.41, 0], [.41, r4(h)], [.16, r4(h)]], "path": path, **CANT})
    F.names.append(nm)
RC = (0.0, CHIN_Y + DY1 * HH - .004, HZ - .03 * HH)
F.rays("crown rays", RC, 7, .155, 26.0, .02, .088, arc=math.radians(200), face=0.0, sides=6,
       about="its SEVEN RAYS, the seven seas and continents, each some 2.7 m: spikes fanned round the front, rising from the band", **CANT)
# THE ARMS: the right raised with the torch, the sleeve fallen to the shoulder; the left holding the tablet to her side
JR, JL = (-.21, 1.44, -.004), (.21, 1.44, -.004)
F.tube("right arm", [(*JR, .072), (-.243, 1.56, .006, .07), (-.27, 1.672, .016, .062)], sides=12, about="the RIGHT ARM raised, 12.8 m, in its sleeve", **CANT)
F.blob("right elbow", [(-.272, 1.675, .016)], .055, .058, .055, sides=10, **CANT)
F.tube("right forearm", [(-.272, 1.675, .016, .054), (-.285, 1.78, .025, .046), (-.295, 1.875, .03, .038)], sides=12, about="the forearm bare where the sleeve has fallen", **CANT)
F.blob("right fist", [(-.298, 1.915, .032)], .046, .058, .044, sides=10, about="the fist round the torch's handle", **CANT)
F.tube("right thumb", [(-.27, 1.9, .07, .014), (-.285, 1.925, .072, .012), (-.297, 1.94, .066, .01)], sides=6, **CANT)
F.tube("sleeve drape", [(-.268, 1.64, -.035, .028), (-.25, 1.53, -.045, .045), (-.228, 1.42, -.03, .05), (-.205, 1.33, -.02, .045)], sides=10,
       about="the sleeve fallen back from the raised arm, hanging in a deep fold to her side", **CANT)
for k, t in enumerate((-.6, .4, 1.4, 2.6)):
    pts = []
    for j in range(4):
        f = j / 3; cx_, cy_, cz_ = (-.21 + (-.27 + .21) * f, 1.44 + .23 * f, -.004 + .02 * f)
        r_ = .072 - .01 * f
        pts.append((cx_ + r_ * math.sin(t + .3 * f), cy_, cz_ + r_ * math.cos(t + .3 * f), .013))
    F.tube(f"sleeve fold {k + 1}", pts, sides=6, about="the sleeve's folds" if k == 0 else None, **CANT)
F.tube("left arm", [(*JL, .068), (.245, 1.32, -.012, .06), (.258, 1.215, -.022, .054)], sides=12, about="the LEFT ARM down at her side ...", **CANT)
F.blob("left elbow", [(.258, 1.21, -.022)], .05, .052, .05, sides=10, **CANT)
F.tube("left forearm", [(.258, 1.21, -.022, .05), (.266, 1.18, .06, .045), (.272, 1.162, .125, .04)], sides=12, about="... the forearm forward under the tablet", **CANT)
F.blob("left hand", [(.268, 1.16, .152)], .042, .036, .05, sides=10, about="the hand holding the tablet's lower corner", **CANT)
# THE TORCH: the handle, the cup with its gallery, the GILDED FLAME
TX, TZ = -.298, .032
TU = .1                                                                  # (the cup and gallery raised: the flame shorter, its tip where it was)
F.tube("torch handle", [(TX, 1.86, TZ, .02), (TX, 1.99 + TU, TZ, .022)], sides=10, about="the TORCH (Bartholdi's, replaced 1986): its handle ...", **CANT)
F.body("torch cup", [(1.99 + TU, TX, TZ, .024, .024), (2.03 + TU, TX, TZ, .03, .03), (2.08 + TU, TX, TZ, .045, .045), (2.125 + TU, TX, TZ, .066, .066), (2.15 + TU, TX, TZ, .074, .074)],
       sides=20, about="... the cup, swelling to the gallery ...", **CANT)
F.body("torch gallery", [(2.148 + TU, TX, TZ, .1, .1, 4.0), (2.156 + TU, TX, TZ, .1, .1, 4.0)], sides=24, about="... the GALLERY round the flame (closed to visitors since 1916)", **CANT)
TB = [(TX + .093 * math.sin(2 * math.pi * k / 16), TZ + .093 * math.cos(2 * math.pi * k / 16)) for k in range(16)]
A("gallery posts", {"type": "column", "radius": .07, "height": r4(.05 * S), "sides": 6,
                    "at": [P_(*(lambda w: (w[0], w[1], w[2]))(F.world(x, 2.156 + TU, z))) for x, z in TB], **CANT})
F.names.append("gallery posts")
F.body("gallery rail", [(2.202 + TU, TX, TZ, .098, .098), (2.207 + TU, TX, TZ, .098, .098)], sides=24, **CANT)
G0 = 2.156 + TU                                                          # (the flame's foot in the gallery; its tip at 2.448)
F.body("flame", [(G0, TX, TZ, .056, .056), (G0 + .03, TX, TZ, .066, .063), (G0 + .08, TX, TZ - .003, .056, .053), (G0 + .13, TX, TZ - .006, .034, .032),
                 (G0 + .17, TX, TZ - .009, .014, .013), (2.448, TX, TZ - .01, .002, .002)], sides=20,
       about="the FLAME, gilded with 24-carat gold leaf (1986), 46.05 m over her heel", **CANT)
for k in range(6):
    t = 2 * math.pi * k / 6 + .4
    hk = .12 + .025 * (k % 2)                                            # (tall and short by turns)
    F.tube(f"flame tongue {k + 1}", [(TX + .045 * math.sin(t), G0 + .015, TZ + .045 * math.cos(t), .026),
                                     (TX + .07 * math.sin(t + .25), G0 + .06, TZ + .07 * math.cos(t + .25), .024),
                                     (TX + .06 * math.sin(t + .5), G0 + hk * .75, TZ + .06 * math.cos(t + .5), .012),
                                     (TX + .042 * math.sin(t + .7), G0 + hk, TZ + .042 * math.cos(t + .7), .002)],
           sides=8, about="the flame's tongues, licking up round it" if k == 0 else None, **CANT)
# THE TABLET (tabula ansata) in her left hand: 7.19 m long, 4.14 m wide, 0.61 m thick, leaning back against her side,
# JULY IV MDCCLXXVI on its face in Roman letters
TW_, TL_, TT_ = 4.14, 7.19, .61
PSI = math.radians(62)                                                   # (its face turned to her front-left)
TILT = 13.0
tb = F.world(.3, 1.13, .075)                                             # (its lower edge's middle)
nrm = (math.sin(PSI), math.cos(PSI)); wid = (math.cos(PSI), -math.sin(PSI))
LEAN = {"deg": TILT, "toward": [r4(-nrm[0]), r4(-nrm[1])], "at": [r4(tb[0]), r4(tb[1]), r4(tb[2])]}
A("tablet", {"type": "loft", "axis": "y", "sides": 4, "smooth": 1, "lean": LEAN, "cantilever": True,
             "sections": [{"s": 0, "a": r4(TW_ / 2 - .12), "b": r4(TT_ / 2), "n": 12}, {"s": r4(TL_), "a": r4(TW_ / 2 + .1), "b": r4(TT_ / 2), "n": 12}],
             "at": [[r4(tb[0]), r4(tb[1]), r4(tb[2]), r4(PSI)]]},
  about="the TABLET, a tabula ansata 7.19 x 4.14 m, held to her side, a little wider at its head (the keystone shape)")
F.names.append("tablet")
# its raised border, and the letters
def tpt(u, w, out=0.0):
    """a point on the tablet's face: u across (+: toward wid), w up from its foot, out beyond the face"""
    d = TT_ / 2 + out
    return [r4(tb[0] + u * wid[0] + d * nrm[0]), r4(tb[1] + w), r4(tb[2] + u * wid[1] + d * nrm[1])]
hw = lambda w: (TW_ / 2 - .12) + (.22 * w / TL_)                         # (the half-width at w up)
bord = [tpt(-hw(.15) + .25, .25, .03), tpt(hw(.15) - .25, .25, .03), tpt(hw(TL_ - .25) - .25, TL_ - .25, .03), tpt(-hw(TL_ - .25) + .25, TL_ - .25, .03)]
A("tablet border", {"type": "sweep", "closed": True, "pitch": True, "sharp": True, "step": 2.0, "lean": LEAN, "cantilever": True, "profile": [[-.1, -.1], [.1, -.1], [.1, .1], [-.1, .1]],
                    "path": bord}, about="the tablet's raised border")
F.names.append("tablet border")
GLYPH = {"J": [[(.75, 1), (.75, .2), (.55, 0), (.2, 0), (.05, .2)]], "U": [[(.05, 1), (.05, .2), (.25, 0), (.55, 0), (.75, .2), (.75, 1)]],
         "L": [[(.05, 1), (.05, 0), (.7, 0)]], "Y": [[(.05, 1), (.4, .5), (.75, 1)], [(.4, .5), (.4, 0)]], "I": [[(.3, 1), (.3, 0)]],
         "V": [[(.0, 1), (.4, 0), (.8, 1)]], "M": [[(.0, 0), (.05, 1), (.45, .3), (.85, 1), (.9, 0)]],
         "D": [[(.05, 0), (.05, 1), (.45, 1), (.75, .75), (.75, .25), (.45, 0), (.05, 0)]], "C": [[(.75, .85), (.5, 1), (.25, 1), (.05, .75), (.05, .25), (.25, 0), (.5, 0), (.75, .15)]],
         "X": [[(.0, 1), (.8, 0)], [(.0, 0), (.8, 1)]]}
ADV = {"I": .55, "M": 1.05, "V": .9, "X": .9}
paths = []
for row, (txt, w0, hgt) in enumerate((("JULY IV", TL_ * .58, .62), ("MDCCLXXVI", TL_ * .38, .5))):
    wd = sum((ADV.get(c, .9) if c != " " else .5) for c in txt) * hgt * .62
    u = -wd / 2
    for c in txt:
        if c == " ": u += .5 * hgt * .62; continue
        for st in GLYPH[c]:
            pp = []
            for j, (gx, gy) in enumerate(st):
                pp.append(tpt(u + gx * hgt * .62, w0 + gy * hgt, .015 + .003 * j))   # (read from its front: left to right along wid)
            paths.append(pp)
        u += ADV.get(c, .9) * hgt * .62
A("inscription", {"type": "sweep", "pitch": True, "sharp": True, "step": .3, "lean": LEAN, "cantilever": True, "profile": [[-.05, -.05], [.05, -.05], [.05, .05], [-.05, .05]],
                  "paths": paths}, about="JULY IV MDCCLXXVI, the date of the Declaration of Independence, in raised Roman letters")
F.names.append("inscription")
# THE DRAPERY: the stola's long folds to the feet; the palla (mantle) over it from the knees to the waist, its rolled
# upper edge drawn across her breast from the left shoulder to the right hip, its mass falling from the left shoulder
# down her side and back; the sleeve's (above)
def grown(rows, ys, d):
    """a layer laid over a body: its sections at ys, d (design units) out all round"""
    return [(y, u, v, a + d, b + d, n_, a2 + d, b2 + d) for y, (u, v, a, a2, b, b2, n_) in ((y, section_at(rows, y)) for y in ys)]
MANTLE = [r for r in grown(BODY, (.44, .5, .62, .75, .9), .018)] + grown(BODY, (1.0,), .012) + grown(BODY, (1.06,), .006) + grown(BODY, (1.1,), .001)
F.body("mantle", MANTLE, sides=32, smooth=2, open="both", about="the PALLA, the mantle over the stola from the knees to the waist ...", **CANT)
ROLL = [F.world(*(lambda p, y: (p[0], y, p[1]))(surface(BODY, y, math.radians(t), .022), y)) for y, t in
        ((1.455, 60), (1.39, 25), (1.31, -5), (1.22, -35), (1.14, -62), (1.1, -95), (1.1, -130))]
A("mantle roll", {"type": "sweep", "pitch": True, "step": .5, "cantilever": True,
                  "profile": [[r4(.7 * math.cos(2 * math.pi * k / 10)), r4(.7 * math.sin(2 * math.pi * k / 10))] for k in range(10)],
                  "path": [[r4(c) for c in q] for q in ROLL]},
  about="... its upper edge ROLLED across her breast from the left shoulder to the right hip")
F.names.append("mantle roll")
R_ = random.Random(1886)
STOLA = [(math.radians(a + R_.uniform(-4, 4)), .015, .5 - R_.uniform(0, .08), .022 + R_.uniform(0, .012), None, .5, .02) for a in range(-170, 180, 17)]
folds(F, "stola fold", BODY, STOLA, sides=6, about="the STOLA's deep folds falling to her feet", **CANT)
PALLA = [(math.radians(a), .45 + R_.uniform(-.03, .03), 1.06, .024 + R_.uniform(0, .01), math.radians(a + R_.uniform(-12, 12)), .5, .03) for a in range(-150, 170, 20)]
folds(F, "mantle fold", MANTLE, PALLA, sides=6, about="the mantle's folds", **CANT)
BREAST = [(math.radians(a), 1.12, y1, .018, math.radians(a + 28), .55, 0.0) for a, y1 in ((-60, 1.19), (-35, 1.26), (-10, 1.3), (15, 1.36), (40, 1.42))]
folds(F, "breast fold", BODY, BREAST, sides=6, about="the folds drawn up across her breast to the left shoulder", **CANT)
FALL = [(math.radians(a), .4 + .02 * k, 1.44, .03 + .004 * k, math.radians(a - 10), .45, .02) for k, a in enumerate((70, 95, 120, 145, 165, -170))]
folds(F, "fall fold", grown(BODY, (.4, .5, .8, 1.1, 1.3, 1.44), .016), FALL, sides=8, about="the mantle's mass falling from her left shoulder down her side and back", **CANT)
BACK = [(math.radians(a), 1.12, 1.4, .02, math.radians(a + 15), .5, .01) for a in (-150, -170, 170, 150)]
folds(F, "back fold", BODY, BACK, sides=6, **CANT)
# THE FEET: the left forward in its sandal, the right drawn back, its heel raised in the stride; the BROKEN SHACKLE and
# its chain at them, half hidden by the robe
F.tube("left foot", [(.07, .03, .2, .036, .03), (.072, .025, .27, .04, .024), (.075, .013, .33, .04, .012)], sides=10, about="her LEFT FOOT forward in its sandal", **CANT)
F.blob("left toes", [(.075 + .013 * d, .012, .335 - .004 * abs(d)) for d in (-1.5, -.5, .5, 1.5)], .011, .011, .016, sides=6, **CANT)
F.tube("right foot", [(-.085, .012, -.13, .034, .012), (-.085, .03, -.2, .036, .026), (-.085, .07, -.26, .03, .03)], sides=10,
       about="her RIGHT FOOT drawn back, the heel raised: she strides forward", **CANT)
F.blob("right knee", [(-.07, .56, .2)], .06, .075, .045, sides=10, about="the right knee pressing through the drapery", **CANT)
chain(F, "chain", [(-.05, .0, .25), (.02, .0, .31), (.13, .0, .33), (.2, .0, .29)], about="the BROKEN CHAIN at her feet", **CANT)
chain(F, "chain behind", [(-.13, .0, -.24), (-.2, .0, -.3), (-.3, .0, -.31)], **CANT)
SHK = []
for k in range(15):
    a = math.radians(-150 + 300 * k / 14)
    SHK.append(F.world(-.12 + .035 * math.cos(a), .006, .29 + .035 * math.sin(a)))
A("shackle", {"type": "sweep", "step": .3, "profile": [[-.18, 0], [.18, 0], [.18, .3], [-.18, .3]], "path": [[r4(c) for c in p] for p in SHK], **CANT},
  about="the BROKEN SHACKLE, open, lying before her")
F.names.append("shackle")

# ================================================================ INSIDE HER: Eiffel's pylon, the double helix, the stair up the neck, the crown's platform
TOPY = r4(PT + 1.355 * S)                                                # the double helix's head: under her shoulders, 25.5 m over her heel
LEV = [r4(C1 + (TOPY - C1) * k / 5) for k in range(6)]
DH = double_helix(LEV, HR, HR0, a0=110.0, landing=40.0)
for f, k, d in DH["parts"]:
    if k == len(LEV) - 2: d["landing"] = 0                               # (the top flights arrive on floors of their own, at the pylon's head)
    A(f"stair {'ab'[f]} {k + 1}", d, about="the DOUBLE HELIX: two spiral stairs wound one inside the other round Eiffel's pylon, one up and one down, from the attic to her "
                                           "shoulders, never meeting" if (f == 0 and k == 0) else None)
PY = [(sx * .36, sz * .36) for sx in (-1, 1) for sz in (-1, 1)]
A("pylon", box(.2, .2, r4(TOPY - C1), [P_(x, C1, z) for x, z in PY]), about="EIFFEL'S PYLON: four iron posts up her middle, the stairs wound round it (their ties drawn)")
A("pylon ties", box(.92, .12, .16, [P_(0, r4(C1 + 3.0 + 6.0 * k), sz * .36) for k in range(5) for sz in (-1, 1)] +
                      [P_(sx * .36, r4(C1 + 6.0 + 6.0 * k), 0, Q) for k in range(4) for sx in (-1, 1)]))
A("pylon head", {"type": "prism", "plan": {"sides": 16, "radius": .66}, "height": .25, "walked": True, "at": [P_(0, TOPY - .25, 0)]},
  about="the pylon's head: the floor where the stair up the neck begins")
def sector(r0, r1, b0, b1, n_=8):
    """an annular sector's plan, bearings b0..b1 in degrees (atan2(x, z), the stairs' own)"""
    out = [(r1 * math.sin(math.radians(b0 + (b1 - b0) * k / n_)), r1 * math.cos(math.radians(b0 + (b1 - b0) * k / n_))) for k in range(n_ + 1)]
    out += [(r0 * math.sin(math.radians(b1 - (b1 - b0) * k / n_)), r0 * math.cos(math.radians(b1 - (b1 - b0) * k / n_))) for k in range(n_ + 1)]
    return ccw(out)
A0 = 110.0
A("helix heads", {"type": "prism", "plan": {"points": pts_(sector(.66, HR + .05, A0 + 320.0, A0 + 360.0))}, "height": .25, "walked": True, "railing": False, "cantilever": True,   # (iron floors bracketed off the pylon's head)
                  "at": [P_(0, TOPY - .25, 0, math.radians(180.0 * f)) for f in (0, 1)]},
  about="where the two stairs arrive, either side of the pylon's head")
A("rest platforms", {"type": "prism", "plan": {"points": pts_(sector(.5, HR0 + .02, A0 + 320.0, A0 + 360.0))}, "height": .2, "walked": True, "railing": False, "cantilever": True,
                     "at": [P_(0, r4(y - .2), 0, math.radians(180.0 * f)) for y in LEV[1:-1] for f in (0, 1)]},
  about="at every landing a little iron platform off it toward the pylon: a place to stand aside and rest")
CRY = r4(PT + (CHIN_Y + .564 * HH) * S)                                  # the crown's platform, the windows at eye height over it
NS = round((CRY - TOPY) / .2)
NB0 = -60.0                                                             # (its foot's bearing; its head's then NB0 + NS * 23)
A("neck stair", {"type": "spiral-stair", "radius": 1.05, "newel": .1, "turn": 23, "top": r4(CRY - TOPY), "steps": NS, "post": True, "landing": 0,
                 "at": [P_(0, TOPY, 0, math.radians(NB0))]}, about="the narrow spiral up her neck into the head")
NE = NB0 + NS * 23.0
# the platform in the head: inside the skull at its level, the well the stair comes up through
hy = CHIN_Y + .564 * HH
PLAT = []
for k in range(28):
    t = 2 * math.pi * k / 28
    x, z = surface(HROWS, hy, t, -.001)   # (its edge against the skin: the head carries it)
    PLAT.append((x * S, z * S))
PLAT = ccw(PLAT)
A("crown platform", {"type": "prism", "plan": {"points": pts_(PLAT), "well": {"radius": 1.12, "sides": 20}}, "height": .2, "railing": False,
                     "at": [P_(0, CRY - .2, 0)]}, about="the CROWN's platform inside the head: 25 windows before it at eye height")
A("crown platform head", {"type": "prism", "plan": {"points": pts_(sector(.1, 1.11, NE, NE + 110.0))}, "height": .2, "railing": False, "at": [P_(0, CRY - .2, 0)]},
  about="its floor over the stair's last turn, where the stair arrives")

# ================================================================ THE ISLAND'S TREES
R2 = random.Random(7)
trees = []
for f in lawns:
    if f.area < 400: continue
    c = f.centre
    if math.hypot(*c) < 70: continue
    k = int(f.area // 700) + 1
    P = f.outer
    xs_ = [p[0] for p in P]; zs_ = [p[1] for p in P]
    tries = 0
    while k > 0 and tries < 60:
        tries += 1
        x, z = R2.uniform(min(xs_), max(xs_)), R2.uniform(min(zs_), max(zs_))
        inside = False
        for i in range(len(P)):
            (x0, z0), (x1, z1) = P[i], P[(i + 1) % len(P)]
            if (z0 > z) != (z1 > z) and x < x0 + (z - z0) * (x1 - x0) / (z1 - z0): inside = not inside
        if inside and all(math.dist((x, z), t[::2]) > 9 for t in trees):
            trees.append((x, .06, z)); k -= 1
plant(D, "broadleaf", trees, name="trees", about="the trees on the island's lawns (placed on the mapped lawns; not surveyed)")

D.first(["sea floor"])
TORCH = PT + 2.448 * S
ABOUT = ("THE STATUE OF LIBERTY (Liberty Enlightening the World; Bartholdi, Eiffel's frame, dedicated 1886) on Liberty Island, New York Harbor. "
         "LIBERTY in green copper, 46 m from her heel to the torch's tip, 93 m from the ground: robed in the stola and the palla, the rolled "
         "edge of the mantle across her breast, striding forward over a broken shackle and chain, her right heel raised; the right arm raised "
         "12.8 m with the torch and its gilded flame; the tablet in her left hand inscribed JULY IV MDCCLXXVI; the classical face, the diadem "
         "with its 25 windows and SEVEN RAYS. Hollow: a double helix of stairs round Eiffel's pylon from the pedestal's attic to her shoulders, "
         "a narrow spiral up the neck to the crown's platform. The PEDESTAL by Richard Morris Hunt (27 m of Stony Creek granite): the battered "
         "base, the die with a Doric portal and bronze doors on each face and the band of ten discs, the loggias framed by corner piers with "
         "four Doric columns, the cornice with the observation balcony, the attic; inside, the lift from the lobby to the attic. The foundation "
         "(to 19.8 m) in FORT WOOD's eleven-pointed star of granite walls, the sally port and the passage to the lobby, the terrace. The island "
         "on the survey: its shore and seawall, the lawns and paved walks, the flagpole, the museum (2019) with its meadow roof, the cafe, the "
         "pavilions, the ferry pier with its canopy and landing stage. Island, fort and buildings: %s. (code/tools/archgen/liberty.py)" % ATTRIBUTION)
FACTS = {"torch": {"parts": ["flame"], "top": r4(TORCH), "value": 93.0, "src": "NPS: ground to tip of torch 305 ft 1 in"},
         "statue": {"parts": ["liberty"], "height": 33.86, "src": "NPS: heel to top of head 111 ft 1 in"},
         "pedestal top": {"parts": ["pedestal top"], "top": PT, "src": "NPS: ground to top of pedestal 154 ft"},
         "pedestal": {"parts": ["pedestal base", "attic"], "height": 27.13, "src": "NPS: 89 ft"},
         "fort": {"parts": ["fort wood"], "points": 11, "src": "OSM; Wikipedia: Fort Wood, an eleven-point star"},
         "crown": {"parts": ["crown windows", "crown rays"], "windows": 25, "rays": 7, "src": "NPS"}}
D.write(f"assets/architecture/{NAME}.json", name="Statue of Liberty", about=ABOUT, params={"detail": 4}, era="1886-today", region="North America", railing={"type": "stone", "height": 1.0},
        facts=FACTS, signature=["liberty", "flame", "tablet", "inscription", "crown rays", "crown windows", "mantle roll", "shackle", "pedestal die",
                                "loggia columns", "pedestal discs", "fort wood", "stair a 1", "museum"])

COPPER = {"color": "#6ba595", "accent": "#4f8a78", "pat": "plaster", "moss": False}
GOLD = {"pattern": "materials/metal", "palette": "gold", "moss": False}
rules = [
    {"parts": ["sea"], "color": "#3d6470", "accent": "#335660", "pat": "plaster", "_about": "the grey-green water of the harbour"},
    {"parts": ["sea floor"], "color": "#46514c", "accent": "#3c4642", "pat": "plaster"},
    {"parts": ["flame"] + [n for n in D.parts if n.startswith("flame tongue")], **GOLD, "_about": "the flame gilded with gold leaf"},
    {"parts": ["crown windows"], "color": "#1f2a2c", "accent": "#162022", "pat": "plaster", "moss": False, "_about": "the crown's windows, dark glass"},
    {"parts": F.names, **COPPER, "_about": "the copper weathered to its blue-green patina (verdigris), complete by about 1920"},
    {"parts": ["pylon", "pylon ties", "pylon head"], "pattern": "materials/metal", "palette": "iron", "moss": False, "_about": "Eiffel's iron (now steel) pylon"},
    {"parts": [m for n in D.parts if n.startswith("stair ") or n == "neck stair" for m in (n, n + " railing", n + " landing railing")] + ["crown platform", "crown platform head", "helix heads", "rest platforms"], "pattern": "materials/metal", "palette": "iron", "moss": False,
     "_about": "the stairs of iron"},
    {"parts": ["bronze doors"], "color": "#5a4a32", "accent": "#463a26", "pat": "plaster", "_about": "the bronze doors"},
    {"parts": ["pedestal base", "pedestal die"], "surface": "wall", "pattern": "stone/banded ashlar", "palette": "liberty-granite", "_about": "the rusticated Stony Creek granite"},
    {"parts": ["pedestal base", "pedestal die", "foundation"], "side": "in", "pattern": "stone/plaster", "palette": "granite", "_about": "concrete inside"},
    {"parts": ["foundation", "foundation top"], "pattern": "stone/ashlar", "palette": "granite", "_about": "the foundation's granite-faced concrete"},
    {"parts": ["fort wood", "fort parapet", "fort coping", "fort flights", "passage wall l", "passage wall r"], "pattern": "stone/ashlar", "palette": "granite",
     "_about": "Fort Wood's grey granite"},
    {"parts": ["fort terrace", "lobby roof", "island", "ferry pier"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite", "_about": "the paved walks and the terrace"},
    {"parts": ["island", "landing stage"], "surface": "wall", "pattern": "stone/ashlar", "palette": "granite", "_about": "the seawall"},
    {"parts": LAWNS + ["museum"], "surface": "floor", "pattern": "materials/grass", "palette": "lawn", "_about": "the lawns; the museum's meadow roof"},
    {"parts": ["museum"], "surface": "wall", "pattern": "stone/ashlar fine", "palette": "granite", "_about": "the museum's granite"},
    {"parts": [n for n in D.parts if n.startswith("museum glazing")], "color": "#3a4a52", "accent": "#2e3c44", "pat": "plaster", "_about": "its glass front"},
    {"parts": ["ferry pier", "gangway", "landing stage", "pier canopy posts"], "pattern": "timber/planks", "palette": "oak-grey", "_about": "the pier's timber"},
    {"parts": ["pier canopy"], "color": "#43b3ae", "accent": "#3a9c97", "pat": "plaster", "_about": "the canopy's green roof (OSM roof:colour)"},
    {"parts": ["flagpole", "flagpole base"], "color": "#c8c8c4", "accent": "#b0b0ac", "pat": "plaster"},
    {"parts": ["flag"], "color": "#b22234", "accent": "#f4f4f4", "pat": "plaster", "_about": "the flag"},
    {"parts": ["shaft", "shaft cap"] + [n for n in D.parts if n.startswith("shaft ")], "color": "#c9c6bf", "accent": "#b5b2ab", "pat": "plaster"},
    {"parts": ["loggia room"], "color": "#4a4644", "accent": "#3c3836", "pat": "plaster", "_about": "the loggias' rooms in shadow behind the columns, inside and out"},
    {"parts": [n for n in D.parts if n.startswith("trees") and "crown" in n], "color": "#4d7034", "accent": "#3c5a28", "_about": "the trees' crowns"},
    {"parts": [n for n in D.parts if n.startswith("trees") and "trunk" in n], "color": "#5a4632", "accent": "#4a3a2a", "_about": "their trunks"},
    {"parts": ["lobby", "attic"], "side": "in", "color": "#d6d1c6", "accent": "#c4beb2", "pat": "plaster", "_about": "inside: plaster"},
    {"parts": [b[1] for b in BLD], "pattern": "stone/plaster", "palette": "granite", "_about": "the island's buildings"},
    {"surface": "roof", "pattern": "stone/ashlar fine", "palette": "liberty-granite"},
    {"pattern": "stone/ashlar fine", "palette": "liberty-granite", "_about": "the pinkish-grey Stony Creek granite of the pedestal"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Statue of Liberty", "building": f"architecture/{NAME}",
           "_about": "The Statue of Liberty (code/tools/archgen/liberty.py): the copper green with its patina, the flame gilded; the pedestal in pinkish-grey Stony "
                     "Creek granite, the fort's and the foundation's grey granite; the island's paving, lawns, the museum's meadow roof.",
           "stone": {"color": "#d0ccc9", "accent": "#b5afab", "pat": "ashlar"}, "rules": rules})
print(NAME, "torch %.2f" % TORCH, "head top %.2f" % (PT + 1.8 * S), "crown platform", CRY, "helix", LEV, DH["steps"], "parts", len(D.parts),
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
