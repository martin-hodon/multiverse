# THE MOSQUE-MADRASA OF SULTAN HASAN, Cairo (1356-63, for the Mamluk sultan an-Nasir Hasan), rebuilt 2026-12-22 on its
# OpenStreetMap outline ((c) OpenStreetMap contributors, ODbL 1.0; code/tools/archgen/osm/sultan-hasan.json).
#
# THE PLAN. The frame is the building's own: x along its long axis toward the QIBLA (bearing 134 deg, south-east), z
# across it toward the south-west (Sharia Sultan Hasan), y up -- OSM's frame turned -44 deg (Site yaw). The block's
# outline is OSM's way (the NE front straight along the street to al-Rifa'i with its slight bend, the SW front bent
# along Sharia Sultan Hasan, the NW end slanting); OSM draws the SE end as one slanting line across the mausoleum's
# corners -- here the block's SE wall stands square at x 48 (the qibla wall's back) and the MAUSOLEUM projects from it,
# free on three sides (de.wikipedia), 24.5 m, so the whole is 147 m long (sources: 150-155) and 68-88 m wide (OSM:
# 88 at the court, 62 at the NW end; Wikipedia's 68 an average).
# INSIDE, as built, a solid of rooms and cells round the spaces one walks: the bent ENTRANCE (the portal at the north
# end of the NE front, turned 17 deg off the wall so that it shows from the Citadel; the domed vestibule; the passage
# turning left along the NE front, then right into the court's north corner); the COURT (34.6 x 32 m) with the
# ablution fountain under its wooden dome on eight columns; the four IWANS, pointed barrel vaults open to the court --
# the QIBLA IWAN 19.2 m wide, 26 m deep, 28 m to its crown (the largest vault of its age; its inscription band, the
# mihrab, the stone minbar, the dikka on its columns); the four MADRASAS in the corners, one for each school of law --
# Hanafi (S, the largest) and Shafi'i (E) flanking the qibla iwan, Maliki (W) and Hanbali (N) by the NW iwan -- each
# entered from the court by a bent passage through an ablaq doorway, round its own small deep court with its own iwan
# facing the qibla and four storeys of cells' windows; the MAUSOLEUM behind the qibla wall, two doors either side of the
# mihrab, a 21 m square hall 30 m high (de.wikipedia), muqarnas pendentives, the 1671 wooden dome 21 m across, its tip
# 48 m; the two MINARETS flanking it on the SE, the south one (the original) 81.6 m (Structurae; 84 m over the street of
# its day), the north one the shorter Ottoman replacement of 1671 (~55 m, estimated).
# OUTSIDE the walls 36 m, cut into tall recessed PANELS (six to a long front, de.wikipedia) each with two columns of
# two-tier windows over four storeys (8 windows a column), the panels' stalactite heads, the MUQARNAS CORNICE standing
# 1.5 m out (not on the NW end: Wikipedia), the FLEUR-DE-LIS CRESTING where it survives, round the mausoleum.
# ESTIMATED: the iwans other than the qibla one (14.5/13.6 m wide), the madrasas' courts and iwans, the vestibule and
# passages' sizes, the portal's recess (9 m, the hood springing at 22 m), the windows' sizes, the north minaret.
# NOT BUILT: the cells' rooms (the madrasas are solid behind their windows), the ruined dependencies on the NW end, the
# bronze doors' work, the marble panelling, the dome's 17th-century painting. Context: the street and the square
# (Midan Salah ad-Din) as ground; al-Rifa'i's plot only as its kerb.
# Frame: x along the axis to the qibla (SE), z across toward SW, y up.   python3 code/tools/archgen/sultan_hasan.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, muqarnas, muqarnas_box, tiles, POINTED, FLAT
from osmplan import Site, ATTRIBUTION
from shapes import inset_points, onion_height
from geom import area, clip
from timurid import Frame, pishtaq, panel, niche_frame
from mamluk import run_frame, on_run, stalactite_cornice, fleur_cresting, panel_hoods, ablaq_door, minaret

D = Doc()
A = D.add
Q = math.pi / 2
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
P4 = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
G, F, H = 0.3, 1.2, 36.0          # the street's top, the floor inside, the walls' top
MT = 33.0                         # the top of the built mass inside (the roofs behind the parapets)
T = 2.5                           # the outer walls

# ---- the survey -------------------------------------------------------------------------------------------------------
S = Site("sultan-hasan", origin=(30.03231, 31.25627), yaw=-44)
osm = [f for f in S.find() if f.tags.get("name:en") == "Sultan Hassan Mosque"][0].outer
rifai = [f for f in S.find() if f.tags.get("name:en") == "Al-Rifa'i Mosque"][0].outer
# OSM's ring: [E corner, S corner, SW bend, W corner, N corner, NE bend]
E_, S_, SWb, W_, N_, NEb = osm
XQ = 48.0                         # the block's SE wall (the qibla wall's back face)
def on_line(p, q, x): t = (x - p[0]) / (q[0] - p[0]); return [x, p[1] + (q[1] - p[1]) * t]
NEc, SEc = on_line(NEb, E_, XQ), on_line(SWb, S_, XQ)
OUT = [N_, NEb, NEc, SEc, SWb, W_]                   # the block, round from the north corner by the east
OUT = [[r4(x), r4(z)] for x, z in OUT]
if area(OUT) > 0: ENG = OUT[::-1]
else: ENG = OUT
INN = inset_points(ENG, T)                           # the walls' inner faces (engine winding)
assert abs(area(INN)) < abs(area(ENG))

# ---- the spaces (rectangles in the frame: x0, z0, x1, z1) --------------------------------------------------------------
CX0, CX1, CZ0, CZ1 = -16.1, 18.5, -16.0, 16.0                # the COURT, 34.6 x 32
CC = ((CX0 + CX1) / 2, 0.0)
QW, QX1 = 19.2, 44.5                                         # the qibla iwan: width, its back face (the mihrab)
QS = 14.4                                                    # its springing (crown 28)
MZ, MX1 = 14.0, 72.5                                         # the mausoleum: half its outer side, its SE face
MW = 3.5                                                     # its walls
MR = 3.8                                                     # the minarets' square shafts: half their side
IWANS = {   # name: (x0, z0, x1, z1, springing, mouth-side)
    "qibla": (CX1, -QW / 2, QX1, QW / 2, QS, "-x"),
    "north-west": (-29.1, -7.25, CX0, 7.25, 11.75, "+x"),
    "north-east": (CC[0] - 6.8, -25.0, CC[0] + 6.8, CZ0, 11.4, "+z"),
    "south-west": (CC[0] - 6.8, CZ1, CC[0] + 6.8, 25.0, 11.4, "-z"),
}
VEST = (-41.5, -37.0, -32.5, -27.5)                          # the vestibule behind the portal
PASS = [(-32.5, -33.0, -14.5, -30.0, 5.0),                    # the passage: left along the NE front...
        (-14.5, -33.0, -11.5, CZ0, 5.0)]                      # ...and right into the court's north corner
# the four madrasas: (school, door at the court (x, z, way), passage rects, court rect, iwan rect, iwan springing)
MAD = [
    ("hanafi", (CX1, 12.6, "+x"), [(CX1, 11.6, 24.0, 13.6, 4.2), (22.0, 13.6, 24.0, 20.0, 4.2)], (22.0, 20.0, 34.0, 32.0), (34.0, 21.5, 42.0, 30.5), 6.2),
    ("shafii", (CX1, -12.6, "+x"), [(CX1, -13.6, 24.0, -11.6, 4.2), (22.0, -20.0, 24.0, -13.6, 4.2)], (22.0, -31.0, 33.0, -20.0), (33.0, -29.5, 41.0, -21.5), 6.0),
    ("maliki", (CX0, 12.0, "-x"), [(-31.0, 11.0, CX0, 13.0, 4.2), (-31.0, 13.0, -29.0, 16.5, 4.2)], (-38.0, 16.5, -27.0, 26.5), (-27.0, 18.0, -21.0, 25.0), 5.2),
    ("hanbali", (CX0, -12.0, "-x"), [(-31.0, -13.0, CX0, -11.0, 4.2), (-31.0, -16.5, -29.0, -13.0, 4.2)], (-38.0, -26.5, -27.0, -16.5), (-27.0, -25.0, -21.0, -18.0), 5.2),
]
SCHOOL = {"hanafi": "Hanafi", "shafii": "Shafi'i", "maliki": "Maliki", "hanbali": "Hanbali"}

# ---- the ground: the street, the square, al-Rifa'i's kerb ----------------------------------------------------------------
A("street", box(280.0, 150.0, G, [P4(40.0, 0, -5.0)], walked=True),
  about="the streets round the block and the square before the Citadel (Midan Salah ad-Din), at the street's level")
rk = clip(rifai, lambda p: p[1] + 78.0)
A("al-rifai kerb", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in (rk if area(rk) < 0 else rk[::-1])]}, "height": .25, "walked": True,
                    "at": [P4(0, G, 0)]}, about="al-Rifa'i's plot across the street (1869-1912; not built here, only its kerb)")
# the paving inside the whole block, from the street up to the floor
A("floor", {"type": "prism", "plan": {"points": INN}, "height": r4(F - G), "walked": True, "at": [P4(0, G, 0)]},
  about="the floor of the whole building, a metre over the street (marble in the court)")

# ---- the outer walls, panelled -------------------------------------------------------------------------------------------
cen = (sum(p[0] for p in OUT) / len(OUT), sum(p[1] for p in OUT) / len(OUT))
def outward(a, b):
    """(a, b) or (b, a): the run whose left (its face, run_frame's normal) looks out of the block"""
    L, (mx, mz), _, (nx, nz) = run_frame(a, b)
    return (a, b) if (mx - cen[0]) * nx + (mz - cen[1]) * nz > 0 else (b, a)
# the windows: a plinth, then four storeys of two-tier windows (a square-headed light under a pointed one), 8 a column
WROWS = [(5.2, "rect"), (8.3, "arch"), (11.4, "rect"), (14.5, "arch"), (17.6, "rect"), (20.7, "arch"), (23.8, "rect"), (26.9, "arch")]
PANEL_W, PIER_W, PANEL_TOP = 6.6, 3.0, 31.2
def tiers_for(cols, door=None):
    """the wall's tiers from its foot (G): `cols` the windows' places along it, from its middle"""
    out, y = [], 0.0
    first = [] if door is None else [door]
    out.append({"h": r4(WROWS[0][0] - G), "openings": first})
    y = WROWS[0][0]
    for k, (yy, kind) in enumerate(WROWS):
        h = (WROWS[k + 1][0] if k + 1 < len(WROWS) else 30.0) - yy
        ops = [{"at": r4(c), "width": 1.15, "sill": .35, "springing": 1.85 if kind == "rect" else 1.55,
                "head": FLAT if kind == "rect" else POINTED} for c in cols]
        out.append({"h": r4(h), "openings": ops})
    out.append({"openings": []})
    return out

# the runs of the outline (the SE wall cut round the mausoleum's and minarets' feet)
mx_pairs = list(zip(OUT, OUT[1:] + OUT[:1]))     # (the runs on the walls' outer faces)
def ext(a, b, d):
    L = math.dist(a, b); ex, ez = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    return [a[0] - ex * d, a[1] - ez * d], [b[0] + ex * d, b[1] + ez * d]
runs = {}
for a, b in mx_pairs:
    a, b = outward(a, b)
    L, (mx, mz), yaw, (nx, nz) = run_frame(a, b)
    if nx > .9:                 # the SE wall: two pieces either side of the mausoleum
        za, zb = sorted((a[1], b[1]))
        runs["south-east (north)"] = outward([a[0], za], [a[0], -MZ])
        runs["south-east (south)"] = outward([a[0], MZ], [a[0], zb])
    elif nz < -.9: runs["north-east" if mx > -21 else "north-east (portal)"] = (a, b)
    elif nz > .5: runs["south-west" if mx > 5 else "south-west (long)"] = (a, b)
    else: runs["north-west"] = (a, b)
PANELS = {"north-east": 6, "south-west (long)": 6, "south-west": 4, "south-east (north)": 1, "south-east (south)": 1}
PORTAL_X = -37.0
panel_spots, pier_spots, wall_names = {}, {}, []
for nm, (a, b) in runs.items():
    L, (mx, mz), yaw, n = run_frame(a, b)
    L2 = L
    np_ = PANELS.get(nm, 0)
    pitch = PANEL_W + PIER_W
    # (the panels centred on the run; on the long SW front they keep to its SE end, the NW end plain like the dependencies)
    if nm == "south-west (long)":
        c0 = -L / 2 + (L - np_ * pitch) - 2.0
    elif nm.startswith("south-east"):      # (one panel, on the stretch the minaret leaves free)
        ex_, ez_ = n[1], -n[0]
        zf = (min(a[1], b[1]) + (-MZ - 2 * MR)) / 2 if a[1] < 0 else (max(a[1], b[1]) + (MZ + 2 * MR)) / 2
        c0 = (zf - mz) * ez_ - pitch / 2
    else:
        c0 = -np_ * pitch / 2
    centres = [c0 + pitch * (i + .5) for i in range(np_)]
    cols = [c + s * 1.55 for c in centres for s in (-1, 1)]
    door = None
    if nm == "north-east (portal)":
        # the portal's opening, where the recess runs through the wall
        ex, ez = n[1], -n[0]
        u = (PORTAL_X - mx) * ex + (-41.0 - mz) * ez
        door = {"at": r4(L2 / 2 + u), "width": 13.0, "sill": 0.0, "springing": 28.6, "head": FLAT, "glass": False}
        cols = []
    if nm in ("north-west",):   # a few small windows high up on the plain end
        cols = [-L / 2 + 6 + 8.5 * i for i in range(int((L - 12) // 8.5) + 1)]
    tiers = tiers_for(cols, door)
    if nm == "north-west":
        tiers = [{"h": 18.0, "openings": []}, {"h": 6.0, "openings": [{"at": r4(c), "width": 1.0, "sill": 1.0, "springing": 2.6, "head": POINTED} for c in cols]}, {"openings": []}]
    w = A(f"wall {nm}", {"type": "wall", "width": r4(L2), "height": r4(H - G), "thickness": T, **({"openings": [door]} if door else {"tiers": tiers}), "glass": True,
                         "at": [on_run(a, b, 0.0, 0.0, G)]},
          about="the great WALLS of cut limestone, 36 m, the tall recessed panels with their two-tier windows" if not wall_names else None)
    wall_names.append(w)
    panel_spots[nm] = [(a, b, c) for c in centres]
    piers = []
    for c in centres:
        for s in (-1, 1):
            piers.append(c + s * pitch / 2)
    pier_spots[nm] = sorted(set(round(p, 3) for p in piers))

# the piers between the panels, standing out of the wall (the panels the wall's face behind them)
pp = [on_run(a, b, u, .35, G) for nm, (a, b) in runs.items() for u in pier_spots[nm]]
A("panel piers", box(PIER_W, .7, PANEL_TOP - G, pp), about="the piers between the tall recessed PANELS")
A("panel lintels", box(PANEL_W + .4, .7, H - 3.0 - PANEL_TOP - .4, [on_run(a, b, c, .35, PANEL_TOP) for nm in panel_spots for a, b, c in panel_spots[nm]]),
  about="the wall over each panel, flush with the piers")
panel_hoods(A, "panel hoods", [on_run(a, b, c, 0.0, PANEL_TOP) for nm in panel_spots for a, b, c in panel_spots[nm]], PANEL_W - .2)
# the cornice along the NE, SE and SW fronts (not the NW end), the cresting where it survives: round the mausoleum
corn_runs = [ext(*runs[nm], .2) for nm in runs if nm != "north-west"]
stalactite_cornice(A, "cornice", corn_runs, H - 2.6, h=2.6, out=1.5, tiers=3, cell=.9,
                   about="the MUQARNAS CORNICE, standing 1.5 m out from the top of the walls")

pa, pb = runs["north-east (portal)"]
L_, (pmx, pmz), pyaw, pn = run_frame(pa, pb)
ex, ez = pn[1], -pn[0]
pu = (PORTAL_X - pmx) * ex + (-41.0 - pmz) * ez
px, pz = pmx + ex * pu, pmz + ez * pu                      # the portal's middle on the wall's face
th = math.atan2(pn[0], pn[1]) - math.radians(17)          # turned toward the Citadel (east)
PF = Frame(px, pz, th)
PW_, PH_, Pw, Ps, PD, Pfront = 17.0, 38.0, 10.0, 25.5, 6.0, 3.0
PIT, PDW, PDS = .7, 2.2, 4.4                                  # the recess's back: its inset; the door's width and springing over the floor
PDX, PDZ = PF.w(0.0, Pfront - PD)                         # the door at the recess's back
PDOOR = (PDX - 1.7, PDZ - .8, PDX + 1.7, VEST[1], 6.2)       # the short way from it into the vestibule
# ---- the inside: the mass round the spaces ----------------------------------------------------------------------------------
voids = [VEST, (QX1, -MZ, XQ + 1.0, MZ), PDOOR[:4]] + [r[:4] for r in PASS] + [(CX0, CZ0, CX1, CZ1)] + [v[:4] for v in IWANS.values()]
for _, _, pas, crt, iw, _ in MAD: voids += [p[:4] for p in pas] + [crt, iw]
# the mausoleum's NW wall (the qibla wall) and the block's SE wall are built: the mass stops at their inner faces
xs_ = [p[0] for p in INN]; zs_ = [p[1] for p in INN]
X0i, X1i, Z0i, Z1i = min(xs_), XQ - T, min(zs_), max(zs_)
# (the inner outline: concave at the NE bend -- cut there into two convex halves to clip the rectangles to)
nb = min(range(len(INN)), key=lambda i: math.dist(INN[i], NEb))
xb = INN[nb][0]
HALVES = [clip(INN, lambda p: xb - p[0]), clip(INN, lambda p: p[0] - xb)]
def clip_inn(poly):
    out = []
    for hf in HALVES:
        sg = 1 if area(hf) > 0 else -1
        q = poly
        for i in range(len(hf)):
            a_, b_ = hf[i], hf[(i + 1) % len(hf)]
            q = clip(q, lambda p, a_=a_, b_=b_: sg * ((b_[0] - a_[0]) * (p[1] - a_[1]) - (b_[1] - a_[1]) * (p[0] - a_[0])))
            if len(q) < 3: break
        if len(q) >= 3 and abs(area(q)) > .05: out.append(q)
    return out
rects = tiles(X0i - 1, Z0i - 1, X1i, Z1i + 1, voids)
# (merge rectangles stacked with the same x span)
rects.sort(key=lambda r: (r[0], r[2], r[1]))
merged = []
for r in rects:
    if merged and merged[-1][0] == r[0] and merged[-1][2] == r[2] and abs(merged[-1][3] - r[1]) < 1e-9:
        merged[-1] = (r[0], merged[-1][1], r[2], r[3])
    else: merged.append(r)
mi = 0
for r in merged:
    for q in clip_inn([[r[0], r[1]], [r[2], r[1]], [r[2], r[3]], [r[0], r[3]]]):
        q = q if area(q) < 0 else q[::-1]
        mi += 1
        A(f"mass {mi}", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in q]}, "height": r4(MT - F), "at": [P4(0, F, 0)]},
          about="the building's mass round the spaces: rooms, stairs and the students' cells, stone and brick" if mi == 1 else None)
# the SE wall's inner part beside the qibla iwan (the mass stops at XQ - T): the strip between, both sides of the mausoleum
# ---- caps over the voids (what roofs them, up to the mass's top) -------------------------------------------------------------
GROW = .5
def cap(name, x0, z0, x1, z1, y0, y1=MT, about=None, **kw):
    # (grown into the masses round it -- but not out over the court, where a passage opens on it: there the cap's face
    # would stand out of the court's wall over the doorway)
    g = lambda v, *court: 0.0 if any(abs(v - c) < 1e-6 for c in court) else GROW
    X0, X1, Z0, Z1 = x0 - g(x0, CX1), x1 + g(x1, CX0), z0 - g(z0, CZ1), z1 + g(z1, CZ0)
    return A(name, box(X1 - X0, Z1 - Z0, y1 - y0, [P4((X0 + X1) / 2, y0, (Z0 + Z1) / 2)], **kw), about=about)
# (the passage's roof starts behind the recess's back -- a plain cap would stand out into the recess as a fin -- and the
# strip just behind the back, turned with the portal, is filled from the passage's top to the roof)
cap("portal passage roof", PDOOR[0], PDZ + 1.4, PDOOR[2], PDOOR[3], F + PDOOR[4])
A("portal passage fill", box(4.6, 1.3, r4(MT - F - PDOOR[4]), [PF.at(0.0, F + PDOOR[4], Pfront - PD - .7)]))
for k, (x0, z0, x1, z1, h) in enumerate(PASS):
    cap(f"passage roof {k + 1}", x0, z0, x1, z1, F + h, about="the entrance passage, bending left and right into the court" if k == 0 else None)
for nm, (_, _, pas, crt, iw, s) in zip([m[0] for m in MAD], MAD):
    for k, (x0, z0, x1, z1, h) in enumerate(pas):
        cap(f"{nm} passage roof {k + 1}", x0, z0, x1, z1, F + h)

# ---- the IWANS: pointed barrel vaults open to the court -------------------------------------------------------------------------
def iwan(name, x0, z0, x1, z1, s, way, top_over=2.0, about=None):
    """a pointed barrel from its mouth (on `way`'s side) to its back; its span grown into the side masses"""
    if way in ("-x", "+x"):
        span, depth = z1 - z0, x1 - x0
        mouth = (x0 if way == "-x" else x1, (z0 + z1) / 2); yaw = -Q if way == "-x" else Q
    else:
        span, depth = x1 - x0, z1 - z0
        mouth = ((x0 + x1) / 2, z0 if way == "-z" else z1); yaw = math.pi if way == "-z" else 0.0
    crown = s + span / 2 * math.sqrt(2)
    top = crown + top_over
    A(name, {"type": "barrel", "width": r4(span + 2 * GROW), "length": r4(depth + GROW), "springing": r4(s), "top": r4(top), "head": POINTED,
             "at": [P4(mouth[0], F, mouth[1], yaw)]}, about=about)
    cap(f"{name} roof", x0, z0, x1, z1, F + top)
    return crown, top
iw_top = {}
for nm, (x0, z0, x1, z1, s, way) in IWANS.items():
    iw_top[nm] = iwan(f"{nm} iwan", x0, z0, x1, z1, s, way,
                      about="the QIBLA IWAN: a pointed barrel vault 19.2 m wide, 26 m deep, 28 m to its crown -- the largest vault of its age"
                      if nm == "qibla" else "the court's other IWANS, pointed barrel vaults open to it" if nm == "north-west" else None)
for nm, (_, _, pas, crt, iw, s) in zip([m[0] for m in MAD], MAD):
    iwan(f"{nm} iwan", *iw, s, "-x" if iw[0] >= crt[2] - 1e-6 else "+x",
         about="each madrasa's own iwan, facing the qibla across its court" if nm == "hanafi" else None)

# ---- the court: its fronts, the fountain -----------------------------------------------------------------------------------------
# the court's parapet from the mass's top to the walls' and its small stalactite cornice
crt_runs = [((CX0, CZ0), (CX1, CZ0)), ((CX1, CZ0), (CX1, CZ1)), ((CX1, CZ1), (CX0, CZ1)), ((CX0, CZ1), (CX0, CZ0))]   # (each facing into the court)
A("court parapet", {"type": "enclosure", "plan": {"rect": [r4(CX1 - CX0 + 3.2), r4(CZ1 - CZ0 + 3.2)]}, "thickness": 1.6, "height": r4(H - MT), "interior": False,
                    "glass": False, "at": [P4(CC[0], MT, 0)]}, about="the court's walls rising to the parapet")
stalactite_cornice(A, "court cornice", crt_runs, H - 1.6, h=1.2, out=.6, tiers=2, cell=.7, embed=.3)
fleur_cresting(A, "court cresting", crt_runs, H, h=1.2, w=.8, t=.3, step=1.4)
# the windows over the madrasas' doors (the cells look into the court), drawn with the madrasas' cell windows below
court_win = [P4(x, y, z, -Q if way == "+x" else Q) for (x, z, way) in [m[1] for m in MAD] for y in (F + 8.0, F + 12.5, F + 17.0, F + 21.5)]
dz = []
for (x, z, way) in [m[1] for m in MAD]:
    dz.append(P4(x, F, z, -Q if way == "+x" else Q))
ab = ablaq_door(A, "madrasa doors", dz, 2.0, 4.2, about="the madrasas' doorways framed in ABLAQ: courses of light and dark stone, a joggled lintel")
# the paving of the court, and the fountain
A("court paving", box(CX1 - CX0, CZ1 - CZ0, .06, [P4(CC[0], F - .06, 0)], walked=True), about="the court's marble paving")
FX = CC[0]
A("fountain base", {"type": "prism", "plan": {"sides": 8, "radius": 5.2}, "height": .4, "walked": True, "at": [P4(FX, F, 0, math.pi / 8)]}, about="the ablution FOUNTAIN")
A("fountain basin", {"type": "prism", "plan": {"sides": 8, "radius": 2.2}, "height": 1.0, "flatRoof": True, "at": [P4(FX, F + .4, 0, math.pi / 8)]})
A("fountain columns", {"type": "column", "radius": .3, "height": 6.3, "sides": 10,
                       "at": [P4(FX + 4.6 * math.sin(math.pi / 8 + k * math.pi / 4), F + .4, 4.6 * math.cos(math.pi / 8 + k * math.pi / 4)) for k in range(8)]})
A("fountain ring", {"type": "prism", "plan": {"sides": 8, "radius": 5.4}, "height": 1.1, "at": [P4(FX, F + 6.7, 0, math.pi / 8)]}, about="the band over the columns, inscribed")
A("fountain drum", {"type": "prism", "plan": {"sides": 16, "radius": 4.2}, "height": 1.2, "at": [P4(FX, F + 7.8, 0)]})
A("fountain dome", {"type": "dome", "radius": 4.2, "thickness": 0, "sides": 16, "head": {"profile": "onion", "bulge": 1.12, "neck": .3}, "at": [P4(FX, F + 9.0, 0)]},
  about="its bulbous WOODEN DOME on eight marble columns")
A("fountain finial", {"type": "column", "radius": .12, "height": 1.6, "sides": 6, "at": [P4(FX, F + 9.0 + onion_height(4.2, 1.12, .3) - .1, 0)]})

# ---- the QIBLA IWAN's furniture: inscription band, mihrab, minbar, dikka -----------------------------------------------------------
qx0, qz0, qx1, qz1, _, _ = IWANS["qibla"]
band_y = F + QS - 2.4
A("qibla inscription", box(qx1 - qx0, .12, 1.6, [P4((qx0 + qx1) / 2, band_y, -QW / 2 + .06), P4((qx0 + qx1) / 2, band_y, QW / 2 - .06)]),
  about="the great INSCRIPTION BAND round the qibla iwan, Kufic letters in stucco on a ground of scrolls")
A("qibla inscription back", box(.12, QW, 1.6, [P4(QX1 - .06, band_y, 0)]))
# the qibla wall: in two layers -- the mihrab's niche cut in the front one, the doors to the mausoleum through both
QA, QB = QX1, XQ                                          # its faces (iwan side, mausoleum side)
QWL = 2 * (MZ - MW) + .02                                 # (a wall's openings are measured from its start)
qdoor = lambda: [{"at": r4(QWL / 2 + u), "width": 1.8, "sill": 0, "springing": 3.2, "head": FLAT} for u in (-5.6, 5.6)]
A("qibla wall front", {"type": "wall", "width": r4(2 * (MZ - MW) + .02), "height": r4(MT - F), "thickness": 1.2,
                       "openings": qdoor() + [{"at": r4(QWL / 2), "width": 2.4, "sill": .3, "springing": 4.2, "head": POINTED}],
                       "at": [P4(QA, F, 0, -Q)]}, about="the QIBLA WALL: the mihrab, and either side of it the doors into the mausoleum")
A("qibla wall back", {"type": "wall", "width": r4(2 * (MZ - MW) + .02), "height": r4(MT - F), "thickness": r4(QB - QA - 1.2), "openings": qdoor(),
                      "at": [P4(QA + 1.2, F, 0, -Q)]})
A("mihrab hood", {"type": "dome", "radius": 1.2, "thickness": .25, "sweep": .5, "sides": 12, "head": {"profile": "pointed", "spread": .3},
                  "at": [P4(QA + 1.2, F + 4.5, 0, Q)]}, about="the MIHRAB, its niche under a pointed hood")
# the marble panelling of the qibla wall, either side of the mihrab and round the doors
_dd = [(-QW / 2, -6.6), (-4.6, -1.9), (1.9, 4.6), (6.6, QW / 2)]
for k, (a_, b_) in enumerate(_dd):
    A(f"qibla dado {k + 1}" if k else "qibla dado", box(.12, b_ - a_, 7.0, [P4(QA - .06, F, (a_ + b_) / 2)]),
      about="the marble panelling of the qibla wall" if not k else None)
A("mihrab columns", {"type": "column", "radius": .16, "height": 4.5, "sides": 8, "at": [P4(QA - .2, F, -1.55), P4(QA - .2, F, 1.55)]})
mf = Frame(QA, 0.0, -Q)
panel(A, "mihrab frame", mf, niche_frame(1.2, 4.5, b=.6, top=1.4), 0.0, F, 0.0, t=.1, about="the mihrab's frame of coloured marble")
# the stone MINBAR, to the mihrab's right (south-west of it), climbing toward the qibla wall
mbx0, mbz = QA - 7.3, 3.1
A("minbar", {"type": "flight", "width": 1.1, "run": .3, "rise": .18, "base": r4(F), "top": r4(F + 3.6), "landing": 0,
             "at": [P4(mbx0, 0, mbz + 1.1 / 2, 0)]}, about="the stone MINBAR: its flight up to the preacher's seat")
A("minbar seat", box(1.2, 1.1, 3.6, [P4(mbx0 + 6.6, F, mbz)], flatRoof=True))
A("minbar sides", box(6.0 + 1.2, .25, 3.9, [P4(mbx0 + 3.6, F, mbz - .69), P4(mbx0 + 3.6, F, mbz + .69)]))
A("minbar gate", {"type": "wall", "width": 1.6, "height": 4.4, "thickness": .3,
                  "openings": [{"at": .8, "width": 1.0, "sill": 0, "springing": 2.4, "head": POINTED}], "at": [P4(mbx0 - .3, F, mbz, -Q)]})
A("minbar canopy columns", {"type": "column", "radius": .1, "height": 2.4, "sides": 6,
                            "at": [P4(mbx0 + 6.0 + dx, F + 3.6, mbz + dzz) for dx in (.15, 1.05) for dzz in (-.5, .5)]})
A("minbar canopy", {"type": "dome", "radius": .75, "thickness": 0, "sides": 8, "head": {"profile": "onion", "bulge": 1.15, "neck": .3},
                    "at": [P4(mbx0 + 6.6, F + 6.0, mbz)]}, about="the canopy over the preacher's seat")
A("minbar canopy base", box(1.4, 1.4, .25, [P4(mbx0 + 6.6, F + 5.85, mbz)]))
# the DIKKA: the muezzins' platform on its columns near the iwan's mouth
dkx = qx0 + 3.0
A("dikka columns", {"type": "column", "radius": .2, "height": 2.8, "sides": 8,
                    "at": [P4(dkx + dx, F, dzz) for dx in (-1.6, 1.6) for dzz in (-3.4, -1.1, 1.1, 3.4)]}, about="the DIKKA: the marble platform of the muezzins on its columns")
A("dikka", box(4.0, 7.6, .4, [P4(dkx, F + 2.8, 0)]))
A("dikka parapet", {"type": "enclosure", "plan": {"rect": [4.0, 7.6]}, "thickness": .15, "height": .8, "interior": False, "glass": False,
                    "at": [P4(dkx, F + 3.2, 0)]})

# ---- the PORTAL: turned 17 degrees off the NE front, a cascade of muqarnas in its hood -------------------------------------------
po = pishtaq(A, "portal", PF, 0.0, Pfront, PW_, PH_, Pw, Ps, PD, it=PIT, shaft=0, alfiz=1.0, alfiz_in=.3, arch_band=.6,
             tiers=(7, 9, 11, 13, 15, 17, 19, 21, 23), cell=.07, door=False, closer=False,
             about="the PORTAL, 38 m: its tall recess under a cascade of MUQARNAS, turned off the street so that it shows from the Citadel")
# (the recess's back: the half cylinder with its middle bay left open -- the component's own door there would be s * .45
# = 11.5 m tall -- and in that bay a wall with the real door, 2.2 m wide; behind it the closing wall with the same door)
D.parts["portal iwan"]["build"] = ["back", "hood"]
D.parts["portal iwan"]["params"]["door"] = 2.6
_nb = 4 * max(3, min(4, math.floor(math.pi * (Pw / 2 + PIT) / (2 * (2.6 + .2)))))      # (the component's own count of bays)
_bw = 2 * (Pw / 2 + PIT) * math.sin(math.pi / _nb) + .1
_bv = (Pw / 2 + PIT) - (Pw / 2) * math.cos(math.pi / _nb)
pdoor = lambda w_: [{"at": r4(w_ / 2), "width": PDW, "sill": r4(F), "springing": r4(F + PDS), "head": POINTED}]
A("portal back bay", {"type": "wall", "width": r4(_bw), "height": r4(Ps), "thickness": r4(_bv + .05), "glass": False, "openings": pdoor(_bw),
                      "at": [PF.at(0.0, 0.0, Pfront - PD + _bv)]}, about="the recess's back with the door into the vestibule")
A("portal back", {"type": "wall", "width": r4(Pw + .1), "height": r4(Ps + Pw / 2 * math.sqrt(2) + .1), "thickness": .6, "glass": False,
                  "openings": pdoor(Pw + .1), "at": [PF.at(0.0, 0.0, Pfront - PD + .6)]})
# its plinth up from the street and the steps up to the door at the recess's back
from stairs import flight_foot
_fx, _fz, _fy = flight_foot(PF.w(0.0, Pfront + 1.55), (-math.sin(th), -math.cos(th)), 3.6)
A("portal floor", box(Pw, PD, r4(F - G), [PF.at(0.0, G, Pfront - PD / 2)], walked=True), about="the recess's floor, up its steps from the street")
A("portal steps", {"type": "flight", "width": 3.6, "run": .3, "rise": .18, "base": r4(G), "top": r4(F), "landing": 0, "at": [P4(_fx, 0, _fz, _fy)]},
  about="the steps up from the street to the portal's door")
# the carving panels on its face either side of the recess (many left smooth when the work stopped in 1361), and its
# own stalactite crest
pan = []                                                      # (each panel's moulded frame: two stiles and two rails)
for sx in (-1, 1):
    for cy, hh in ((3.0, 8.5), (12.5, 7.5)):
        u0 = sx * (Pw / 2 + .7 + .65)
        pan += [("stile", hh, PF.at(u0 + d, G + cy, Pfront + .08)) for d in (-.5, .5)]
        pan += [("rail", .25, PF.at(u0, G + cy + y_, Pfront + .08)) for y_ in (0.0, hh - .25)]
        pan += [("field", hh - .5, PF.at(u0, G + cy + .25, Pfront + .03))]
for kind, hh in sorted({(k, h) for k, h, _ in pan}):
    A(f"portal panel {kind} {hh:g}", box(.25 if kind == "stile" else 1.25, .06 if kind == "field" else .16, hh, [p for k, h, p in pan if (k, h) == (kind, hh)]),
      about="the frames of the carving panels either side of the recess, their fields left smooth when the work stopped" if (kind, hh) == ("rail", .25) else None)
# shallow framed panels on the portal block's flanks (where it stands out of the front)
psd = []
for sx in (-1, 1):
    for y0, hh in ((3.0, 12.0), (17.0, 12.0)):
        psd.append(("field", hh, PF.at(sx * (PW_ / 2 + .03), G + y0, Pfront - 1.3, math.pi / 2)))
        psd += [("stile", hh, PF.at(sx * (PW_ / 2 + .08), G + y0, Pfront - 1.3 + d, math.pi / 2)) for d in (-.95, .95)]
        psd += [("rail", .25, PF.at(sx * (PW_ / 2 + .08), G + y0 + y_, Pfront - 1.3, math.pi / 2)) for y_ in (0.0, hh - .25)]
for kind, hh in sorted({(k, h) for k, h, _ in psd}):
    A(f"portal panel flank {kind} {hh:g}", box(2.15 if kind == "rail" else (.25 if kind == "stile" else 1.7), .06 if kind == "field" else .16, hh,
                                               [p for k, h, p in psd if (k, h) == (kind, hh)]),
      about="framed panels on the portal block's flanks" if (kind, hh) == ("rail", .25) else None)
stalactite_cornice(A, "portal crest", [(PF.w(-PW_ / 2, Pfront), PF.w(PW_ / 2, Pfront))], PH_ - 3.4, h=3.2, out=1.7, tiers=4, cell=1.1, embed=.3,
                   about="the portal's own stalactite crest")

# ---- the VESTIBULE and its dome --------------------------------------------------------------------------------------------------
vx0, vz0, vx1, vz1 = VEST
VH = 8.0
vcx, vcz = (vx0 + vx1) / 2, (vz0 + vz1) / 2 + 1.25
A("vestibule ceiling", {"type": "prism", "plan": {"rect": [r4(vx1 - vx0 + 2 * GROW), r4(vz1 - vz0 + 2 * GROW)], "well": {"radius": 3.9, "sides": 16, "at": [0, 1.25]}},
                        "height": 1.0, "railing": False, "flatRoof": True, "at": [P4((vx0 + vx1) / 2, F + VH, (vz0 + vz1) / 2)]}, about="the VESTIBULE, its ceiling round the dome")
A("vestibule dome", {"type": "dome", "radius": 4.2, "thickness": .4, "sides": 16, "head": {"profile": "pointed", "spread": .3}, "at": [P4(vcx, F + VH + 1.0, vcz)]},
  about="the vestibule's dome")
cap("vestibule roof", vx0, vz0, vx1, vz1, F + VH + 1.0 + 4.2 * 1.3 + .3)

# ---- the MADRASAS: deep courts, their iwans, cells' windows ---------------------------------------------------------------------
cell_win = []
for nm, door, pas, crt, iw, s in MAD:
    x0, z0, x1, z1 = crt
    A(f"{nm} court paving", box(x1 - x0, z1 - z0, .06, [P4((x0 + x1) / 2, F - .06, (z0 + z1) / 2)], walked=True),
      about=f"the {SCHOOL[nm]} MADRASA's court, deep among four storeys of students' cells" if nm == "hanafi" else None)
    sides = [((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))]   # (each facing into the court)
    for a, b in sides:
        L, (mx, mz), yaw, (nx, nz) = run_frame(a, b)
        iw_face = (abs(mx - iw[0]) < 1e-6 or abs(mx - iw[2]) < 1e-6) and abs(nx) > .9
        n = int((L - 2.0) // 2.6)
        for i in range(n):
            u = (i - (n - 1) / 2) * 2.6
            for k, y in enumerate((F + 6.5, F + 11.5, F + 16.5, F + 21.5)):
                if iw_face and abs(u) < (iw[3] - iw[1]) / 2 + 1.0 and y < F + s + (iw[3] - iw[1]) / 2 * 1.5 + 1: continue
                cell_win.append(on_run(a, b, u, 0.0, y))
cell_win += court_win
A("cell windows", box(1.0, .1, 1.9, cell_win), about="the windows of the cells round the madrasas' courts, four storeys: their wooden grilles")
A("cell window heads", box(1.4, .14, .25, [[p[0], r4(p[1] + 1.9), p[2], p[3]] for p in cell_win]))

# ---- the MAUSOLEUM ----------------------------------------------------------------------------------------------------------------
MCX = (QA + MX1) / 2                                          # 58.5: the square's middle
MIN = 2 * (MZ - MW)                                           # 21: the hall
MH = 28.0                                                     # its walls' top
# the faces: tall recessed PANELS with stalactite heads (three on the SE face, two on each side, the rest of the side
# hidden by the minaret), in each a large square-headed window (bronze grilles) low, a pair of pointed windows and an
# oculus over them high; then the broad carved INSCRIPTION BAND round the tomb under the cornice
MPW, MPIER, MPTOP, MREC = 5.6, 2.9, 22.1, .5
MSIDE = (XQ + 2 * MR + MPIER / 2 + .2 + MX1) / 2                # (the side faces' free stretch, past the minarets)
MPAN = {"north-east": [-(MSIDE + d - MCX) for d in (-4.25, 4.25)], "south-west": [MSIDE + d - MCX for d in (-4.25, 4.25)],
        "south-east": [-8.5, 0.0, 8.5]}
def mz_tiers(cs, mihrab=False):
    lower = [c for c in cs if not (mihrab and abs(c) < 1)]       # (none over the mihrab, in the SE face's middle)
    return [{"h": 4.4, "openings": []},
            {"h": 4.6, "openings": [{"at": r4(c), "width": 2.4, "sill": .3, "springing": 3.6, "head": FLAT} for c in lower]},
            {"h": 4.6, "openings": []},
            {"h": 5.2, "openings": [{"at": r4(c + d), "width": 1.1, "sill": .2, "springing": 3.2, "head": POINTED} for c in cs for d in (-.75, .75)]},
            {"h": 1.7, "openings": [{"at": r4(c), "width": 1.4, "sill": .1, "springing": .8, "head": {"profile": "semicircular"}} for c in cs]},
            {"openings": []}]
MWALLS = {"north-east": (MCX, -MZ, math.pi, 2 * MZ), "south-west": (MCX, MZ, 0.0, 2 * MZ), "south-east": (MX1, 0.0, Q, MIN + .02)}
for nm, (x, z, yaw, w) in MWALLS.items():
    A(f"mausoleum wall {nm}", {"type": "wall", "width": r4(w), "height": r4(MH), "thickness": MW, "tiers": mz_tiers(MPAN[nm], nm == "south-east"), "glass": True,
                               "at": [P4(x, 0.0, z, yaw)]},
      about="the MAUSOLEUM: a 21 m square hall behind the qibla wall, free on three sides, its windows in tall recessed panels" if nm == "north-east" else None)
# (the faces' outer runs, each from its start: local x of the wall's placement, the panels' middles along them)
def mface(nm, u, v, y):
    x, z, yaw, w = MWALLS[nm]
    c, sn = math.cos(yaw), math.sin(yaw)
    return P4(x + u * c + v * sn, y, z - u * sn + v * c, yaw)
mpiers, mlint, mhood, mgrill = [], [], [], []
for nm, cs in MPAN.items():
    for c in cs:
        for sx in (-1, 1):
            mpiers.append(mface(nm, c + sx * (MPW + MPIER) / 2, MREC / 2, 0.0))
        mlint.append(mface(nm, c, MREC / 2, MPTOP))
        mhood.append(mface(nm, c, 0.0, MPTOP))
        if not (nm == "south-east" and abs(c) < 1):
            mgrill.append(mface(nm, c, -.6, 4.4 + .3))
mst_up, mst_lo = [], []
for nm, cs in MPAN.items():
    for c in cs:
        mst_up += [mface(nm, c + d, -(MW - .12), 13.6 + .2) for d in (-.75, .75)]
        if not (nm == "south-east" and abs(c) < 1):
            mst_lo.append(mface(nm, c, -(MW - .12), 4.4 + .3))
A("mausoleum stained glass", box(1.1, .04, 3.2, mst_up), about="the tomb's coloured glass, seen from inside")
A("mausoleum stained glass 2", box(2.4, .04, 3.6, mst_lo))
A("mausoleum panel piers", box(MPIER, MREC, MPTOP, mpiers), about="the piers framing the mausoleum's recessed panels")
A("mausoleum panel lintels", box(MPW + .2, MREC, 23.8 - MPTOP, mlint))
panel_hoods(A, "mausoleum panel hoods", mhood, MPW - .2, tiers=3, cell=.7, th=.55, out=.45, about="the stalactite heads of the mausoleum's panels")
A("mausoleum window grilles", box(2.4, .08, 3.6, mgrill), about="the bronze grilles of the tomb's lower windows")
# the inscription band: on the three free faces, standing a little out of the piers
mband = [mface("south-east", 0.0, MREC + .08, 23.8)]
mband += [mface(nm, (MSIDE - MCX) * (1 if nm == "south-west" else -1), MREC + .08, 23.8) for nm in ("north-east", "south-west")]
A("mausoleum inscription", box(2 * MZ + 2 * MREC, .16, 2.0, mband[:1]), about="the broad carved Qur'anic INSCRIPTION BAND round the tomb")
A("mausoleum inscription sides", box(r4(2 * (MX1 - MSIDE) + MREC + .16), .16, 2.0, mband[1:]))
# its mihrab, on the SE wall's inner face (a frame and a shallow niche)
mf2 = Frame(MX1 - MW, 0.0, -Q)
A("mausoleum mihrab back", box(.06, 2.2, 3.8 + 1.1 * 1.414, [P4(MX1 - MW - .03, F, 0)]))
panel(A, "mausoleum mihrab", mf2, niche_frame(1.1, 3.8, b=.55, top=1.2), 0.0, F, 0.0, t=.25, about="the mausoleum's mihrab")
A("cenotaph", box(3.4, 1.8, 1.1, [P4(MCX + 1.5, F, 0)]), about="the cenotaph (the sultan, murdered in 1361, never lay in it)")
A("cenotaph top", box(3.0, 1.4, .5, [P4(MCX + 1.5, F + 1.1, 0)]))
# the wooden screen round it, its gate on the side toward the qibla iwan's doors
_cx = MCX + 1.5
def _grille(w, end):                                          # (the bars: openings every .5 m, `end` clear of the corners)
    n = int((w - 2 * end) // .5)
    return [{"at": r4(w / 2 + (i - (n - 1) / 2) * .5), "width": .38, "sill": .25, "springing": 1.6, "head": FLAT} for i in range(n)]
_scr = [(6.0, P4(_cx, F, 2.2, 0.0)), (6.0, P4(_cx, F, -2.2, math.pi)), (4.4, P4(_cx + 3.0, F, 0.0, Q))] + \
       [(1.7, P4(_cx - 3.0, F, sz * 1.35, -Q)) for sz in (-1, 1)]
for k, w_ in enumerate(sorted({w for w, _ in _scr})):
    A("cenotaph screen" + (f" {k + 1}" if k else ""), {"type": "wall", "width": w_, "height": 2.0, "thickness": .08, "glass": False,
                                                        "openings": _grille(w_, .2 if w_ < 2 else .3), "at": [p for w, p in _scr if w == w_]},
      about="the wooden screen round it, its gate toward the qibla iwan" if not k else None)
A("mausoleum dado", box(MIN - .4, .1, 3.0, [P4(MCX, F, -MZ + MW + .05), P4(MCX, F, MZ - MW - .05)]), about="the tomb's marble panelling")
A("mausoleum dado ends", box(.1, MIN - .4, 3.0, [P4(MX1 - MW - .05, F, 0)]))
A("mausoleum band", box(MIN, .14, 1.4, [P4(MCX, F + 9.0, -MZ + MW + .07), P4(MCX, F + 9.0, MZ - MW - .07)]),
  about="the carved wooden INSCRIPTION BAND round the hall")
A("mausoleum band ends", box(.14, MIN, 1.4, [P4(QB + .07, F + 9.0, 0), P4(MX1 - MW - .07, F + 9.0, 0)]))
A("mausoleum floor", box(MIN + .2, MIN + .2, F - G, [P4(MCX, G, 0)], walked=True))
A("qibla wall sill", box(XQ - QA + .4, 2 * (MZ - MW), F - G, [P4((QA + XQ) / 2, G, 0)], walked=True), about="the floor through the qibla wall's doors")
# the roof round the dome's foot, the zone of transition stepping in, the dome
RW = MIN / 2                                                  # 10.5: the dome's inner radius
A("mausoleum roof", {"type": "prism", "plan": {"rect": [MIN, MIN], "well": {"radius": RW, "sides": 32}}, "height": 1.2, "railing": False,
                     "at": [P4(MCX, MH - 1.2, 0)]})
stalactite_cornice(A, "mausoleum cornice", [((MX1, -MZ), (XQ + 2 * MR, -MZ))[::1], ((MX1, MZ), (MX1, -MZ)), ((XQ + 2 * MR, MZ), (MX1, MZ))], MH - 2.2, h=2.0, out=.9, tiers=3, cell=.8, ends=.9)
fleur_cresting(A, "mausoleum cresting", [((MX1, -MZ), (XQ + 2 * MR, -MZ)), ((MX1, MZ), (MX1, -MZ)), ((XQ + 2 * MR, MZ), (MX1, MZ))], MH, h=1.8, w=1.1, t=.45, step=1.35,
               about="the FLEUR-DE-LIS CRESTING round the mausoleum, the only stretch of it that survives")
A("dome zone", {"type": "prism", "plan": {"sides": 8, "radius": r4(12.6 / math.cos(math.pi / 8)), "well": {"radius": RW, "sides": 32}}, "height": .8, "railing": False,
                "at": [P4(MCX, MH + .01, 0, math.pi / 8)]}, about="the zone of transition outside: the square stepped to the octagon")
A("dome zone 2", {"type": "prism", "plan": {"sides": 16, "radius": r4(11.8 / math.cos(math.pi / 16)), "well": {"radius": RW, "sides": 32}}, "height": .5, "railing": False,
                  "at": [P4(MCX, MH + .8, 0, math.pi / 16)]})
DR = 10.5
A("dome drum", {"type": "ring", "count": 32, "rOuter": r4(DR + .25), "rInner": RW, "height": 2.0, "solid": True, "place": [P4(MCX, MH + 1.3, 0)]},
  about="the dome's short drum")
YD = MH + 1.3 + 2.0
DB, DN = 1.08, .05
dh = onion_height(DR, DB, DN)
A("mausoleum dome", {"type": "dome", "radius": r4(DR), "thickness": .7, "sides": 32, "head": {"profile": "onion", "bulge": DB, "neck": DN},
                     "at": [P4(MCX, YD, 0)]}, about="the DOME, 21 m across: the bulbous wooden dome of 1671 on its stepped base")
# (the onion's own crown is round: an ogee point drawn up out of it, to 48 m, then the bronze finial)
A("dome tip", {"type": "column", "radius": 1.1, "height": r4(48.0 - (YD + dh - 1.6)), "sides": 16, "taper": .08, "at": [P4(MCX, YD + dh - 1.6, 0)]},
  about="the dome's pointed crown")
A("dome finial", {"type": "column", "radius": .13, "height": 3.0, "sides": 8, "taper": .5, "at": [P4(MCX, 47.9, 0)]},
  about="the finial: the crescent on its rod, 3 m of gilt bronze")
_cy = 50.55
_cres = [[r4(.62 * math.cos(math.radians(a))), r4(_cy + .62 * math.sin(math.radians(a)))] for a in range(160, 381, 20)] + \
        [[r4(.5 * math.cos(math.radians(a))), r4(_cy + .2 + .5 * math.sin(math.radians(a)))] for a in range(375, 164, -21)]
A("dome finial crescent", {"type": "sweep", "path": [[r4(MCX - .05), 0, 0], [r4(MCX + .05), 0, 0]], "step": 1.0, "profile": _cres})
A("dome finial balls", {"type": "column", "radius": .4, "height": .5, "sides": 10, "taper": .5,
                        "at": [P4(MCX, 48.3, 0), P4(MCX, 49.1, 0)]})
# the muqarnas pendentives inside: the corners turned to the circle in tiers of hanging cells
PSPR = MH - 1.2 - RW                                          # the pendentives' springing: their crown at the roof's underside
A("mausoleum pendentive shells", {"type": "pendentives", "span": MIN, "springing": r4(PSPR), "sides": 32, "at": [P4(MCX, F - F, 0)]},
  about="the pendentives turning the square hall to the dome's circle")
pend = []
RS = MIN / math.sqrt(2)                                         # (their sphere: through the square's corners)
for cxs in (-1, 1):
    for czs in (-1, 1):
        a = math.atan2(cxs, czs)
        for k in range(9):                                      # tiers of wooden cells hung on them, up to the dome's circle
            y = PSPR + 1.0 + k * 1.15
            rh = math.sqrt(max(0.0, RS * RS - (y - PSPR) ** 2)) - .35
            if rh < RW - .05: continue
            half = math.acos(min(1.0, RW / rh)) if rh > RW else 0.0
            half = math.pi / 4 - math.acos(min(1.0, (MIN / 2) / rh)) if rh > MIN / 2 else math.pi / 4
            m = max(1, math.ceil(2 * half * rh / 1.0))          # (cells side by side, the rows touching: a continuous cascade)
            for j in range(m):
                aa = a + (j - (m - 1) / 2) * (2 * half / m) + (.5 * 2 * half / m if k % 2 and m > 1 else 0) * 0
                pend.append(P4(MCX + rh * math.sin(aa), y, rh * math.cos(aa), aa))
A("mausoleum pendentives", box(1.04, .5, 1.15, pend, cantilever=True), about="the MUQARNAS PENDENTIVES: tiers of cells turning the square to the dome's circle")

# ---- the MINARETS flanking the mausoleum on the SE ----------------------------------------------------------------------------------

south = minaret(A, "south minaret", XQ + MR, MZ + MR, 0.0,
                [{"sides": 4, "r": MR, "h": H + 1.0},
                 {"sides": 8, "r": 3.2, "h": 17.2, "balcony": 1.3},
                 {"sides": 8, "r": 2.5, "h": 10.6, "balcony": 1.1}],
                {"r": 1.75, "h": 4.6, "cols": 8, "bulb": 2.2, "bulge": 1.2, "finial": 2.2},
                about="the SOUTH MINARET, 81.6 m, the tallest of medieval Cairo: a square shaft, two octagonal stages each with its balcony "
                      "on muqarnas, the pavilion of columns and its bulb")
north = minaret(A, "north minaret", XQ + MR, -MZ - MR, 0.0,
                [{"sides": 4, "r": MR, "h": H + 1.0},
                 {"sides": 8, "r": 2.9, "h": 5.0, "balcony": 1.1},
                 {"sides": 16, "r": 2.1, "h": 2.5}],
                {"r": 1.4, "h": 2.8, "cols": 8, "bulb": 1.6, "bulge": 1.15, "finial": 1.6},
                about="the NORTH MINARET, the shorter replacement of 1671-72 (the original, with its double head, fell in 1659)")
print(f"south minaret tip {south['tip']:.1f}, north {north['tip']:.1f}, dome tip {YD + dh:.1f} (+finial to 48)")

D.first(["street", "portal floor", "floor", "court paving", "mausoleum floor"] + [f"{m[0]} court paving" for m in MAD])
ABOUT = ("THE MOSQUE-MADRASA OF SULTAN HASAN, Cairo (1356-63), on its OpenStreetMap outline ((c) OpenStreetMap contributors, ODbL 1.0); "
         "x along the axis to the qibla (SE), z toward the SW. The limestone block, 36 m, its tall recessed panels of two-tier windows, the "
         "MUQARNAS CORNICE; the PORTAL, 38 m, turned 17 degrees off the NE front, its hood a cascade of muqarnas; the bent ENTRANCE: vestibule "
         "under its dome, the passage left then right into the COURT; the domed FOUNTAIN; four IWANS, the QIBLA IWAN 19.2 m wide and 28 m high "
         "(inscription band, mihrab, stone minbar, dikka); the four MADRASAS in the corners round their deep courts and iwans; the MAUSOLEUM "
         "behind the qibla wall (doors either side of the mihrab), 21 m square, muqarnas pendentives, the bulbous dome to 48 m, the fleur-de-lis "
         "cresting; the two MINARETS flanking it, the south one 81.6 m. (code/tools/archgen/sultan_hasan.py, mamluk.py)")
D.write("assets/architecture/sultan-hasan.json", name="Mosque-Madrasa of Sultan Hasan", about=ABOUT, params={"detail": 4}, era="1363-today", region="Egypt",
        source=ATTRIBUTION,
        facts={"south minaret": {"parts": ["south minaret finial"], "top": 81.6, "src": "Structurae (84 m over the street of its day: Wikipedia)"},
               "portal": {"parts": ["portal"], "top": 38.0, "src": "Wikipedia"},
               "walls": {"parts": ["wall north-east"], "top": 36.0, "src": "Wikipedia"},
               "dome": {"parts": ["dome tip"], "top": 48.0, "src": "commonly given"},
               "dome diameter": {"parts": ["mausoleum dome"], "width": 21.0, "src": "de.wikipedia"},
               "block": {"length": 150.0, "src": "Wikipedia; OSM way (147 m here)"}},
        signature=["portal", "portal muqarnas", "wall north-east", "cornice tier 1", "panel hoods", "court paving", "qibla iwan", "fountain dome",
                   "mausoleum dome", "mausoleum cresting", "south minaret stage 2", "north minaret stage 2", "hanafi court paving", "mihrab hood", "minbar"])

P = D.parts
nm_has = lambda *ws: [n for n in P if any(w in n for w in ws)]
rules = [
    {"parts": ["mausoleum stained glass", "mausoleum stained glass 2"], "pattern": "glass/tracery diaper", "palette": "paris",
     "_about": "the tomb's windows from inside: coloured glass in stucco grilles"},
    {"parts": [n + " glass" for n in nm_has("mausoleum wall")], "color": "#26363a", "accent": "#1a2629",
     "_about": "the same windows from outside: dark, blue-green behind the grilles"},
    {"parts": ["mausoleum window grilles"], "pattern": "panels/jali", "palette": "bronze", "_about": "the bronze grilles"},
    {"parts": ["mausoleum inscription", "mausoleum inscription sides"], "pattern": "tiles/kufic band", "palette": "muqattam", "_about": "the carved band"},
    {"parts": ["mausoleum pendentives"], "pattern": "timber/panelling", "palette": "pine", "_about": "the wooden muqarnas, painted and gilt"},
    {"parts": "kind:glass", "color": "#2b2723", "accent": "#1c1916", "_about": "the windows dark: wooden grilles and coloured glass behind"},
    {"parts": ["cell windows"], "pattern": "panels/jali", "palette": "walnut", "_about": "the cells' wooden grilles"},
    {"parts": ["mausoleum dome", "fountain dome", "minbar canopy"] + nm_has("bulb"), "surface": "roof", "pattern": "stone/plaster", "palette": "muqattam",
     "_about": "the domes and bulbs, plastered over their wooden frames"},
    {"parts": ["dome finial", "dome finial balls", "fountain finial"] + nm_has("finial"), "pattern": "roofs/gold leaf"},
    {"parts": ["street"], "pattern": "floors/flagstones", "palette": "stone"},
    {"parts": ["al-rifai kerb"], "pattern": "stone/ashlar", "palette": "limestone"},
    {"parts": ["court paving", "mausoleum floor", "fountain base"], "pattern": "floors/opus sectile", "palette": "marble-inlay", "_about": "the court's marble mosaic floor (1912)"},
    {"surface": "floor", "pattern": "floors/flagstones", "palette": "marble-grey"},
    {"parts": ab["dark"], "pattern": "stone/marble", "palette": "basalt", "_about": "the ABLAQ: the dark courses"},
    {"parts": ab["light"], "pattern": "stone/marble", "palette": "carrara"},
    {"parts": ["qibla inscription", "qibla inscription back", "fountain ring"], "pattern": "tiles/kufic band", "palette": "muqattam", "_about": "the Kufic inscription bands"},
    {"parts": ["mausoleum band", "mausoleum band ends"] + nm_has("cenotaph screen"), "pattern": "timber/wood", "palette": "walnut",
     "_about": "the wooden inscription band, the screen and the wooden muqarnas"},
    {"parts": ["mausoleum mihrab back"], "pattern": "stone/revetment", "palette": "marble-green", "_about": "the tomb mihrab's coloured marble"},
    {"parts": ["mihrab frame", "mausoleum mihrab"], "pattern": "stone/striped marble", "palette": "marble-bw", "_about": "the mihrabs' banded marble"},
    {"parts": ["fountain columns", "mihrab columns", "cenotaph", "cenotaph top", "dikka", "dikka columns", "dikka parapet"], "pattern": "stone/marble", "palette": "carrara",
     "_about": "white marble: the columns, the dikka, the cenotaph"},
    {"parts": ["mausoleum dado", "mausoleum dado ends"] + nm_has("qibla dado"), "pattern": "stone/revetment", "palette": "marble-grey", "_about": "the marble panelling of the qibla wall and the tomb"},
    {"parts": [n for n in nm_has("muqarnas", "cornice", "hoods", "cells", "collar", "corbel", "pendentives") if n != "mausoleum pendentives"] + ["portal alfiz", "portal alfiz lintel", "portal arch band"],
     "pattern": "stone/ashlar fine", "palette": "muqattam", "_about": "the carved stalactites and bands"},
    {"parts": nm_has("cresting"), "pattern": "stone/ashlar fine", "palette": "muqattam"},
    {"parts": nm_has("panel field", "flank field"), "pattern": "stone/ashlar", "palette": "muqattam", "_about": "the portal's panels, smooth: their carving never begun"},
    {"parts": nm_has("portal panel"), "pattern": "stone/ashlar fine", "palette": "muqattam", "_about": "their moulded frames"},
    {"pattern": "stone/ashlar", "palette": "muqattam", "_about": "the honey limestone (from the Muqattam hills, and the casing of the Giza pyramids)"}]
write_json("assets/finishes/sultan-hasan.json", {"name": "Mosque-Madrasa of Sultan Hasan", "building": "architecture/sultan-hasan",
           "_about": "Sultan Hasan (written by code/tools/archgen/sultan_hasan.py): honey-coloured limestone, ablaq doorways, marble mihrabs and dikka, "
                     "wooden muqarnas and inscription band in the mausoleum, plastered domes, gilt finials.",
           "stone": {"color": "#d6c09a", "accent": "#a88e68", "pat": "ashlar"}, "rules": rules})
print("sultan-hasan index", "added" if index_add(("Architecture", "architecture/sultan-hasan"), ("Finishes", "finishes/sultan-hasan")) else "unchanged")
