# THE CHRYSLER BUILDING, New York (William Van Alen, 1928-30): 77 storeys of white and grey brick rising in SETBACKS from
# the whole lot at Lexington Avenue and 42nd Street to a square shaft, and on it the CROWN of Nirosta stainless steel --
# seven tiers of radiating ARCHES diminishing as they climb, every arch pierced by a sunburst of TRIANGULAR windows --
# and out of it the VERTEX, the needle assembled inside the crown and raised through it in 1929 to make it for eleven
# months the tallest building in the world. At the 31st floor's corners winged radiator caps over a frieze of hubcaps;
# at the 61st floor's corners the steel EAGLE gargoyles leaning out over the street.
#
# NUMBERS (Wikipedia "Chrysler Building"): 319 m to the needle's tip, the roof (the crown's top) 282 m, the top floor
# 274 m, 77 floors; the lot 201 ft (61 m) on Lexington, 167 ft (51 m) on 42nd Street, 205 ft (62 m) on 43rd Street,
# "roughly a trapezoid", its east side aslant on the old Boston Post Road; the lowest 16 floors straight up from the
# lot lines, a recess on one side making the plan a U above the 4th floor; setbacks at floors 16, 18, 23, 28 and 31,
# none from the 31st to the 60th (the shaft); the crown "seven radiating terraced arches ... a cruciform groin vault of
# seven concentric members with setbacks", Nirosta steel in a sunburst with triangular windows; the spire ~38 m over
# the roof (Van Alen's needle 185 ft, 8 ft square at its foot); the Cloud Club on 66-68, the observatory on the 71st.
# Black Shastone granite at the foot, white Georgia marble on floors 2-4, white brick above, the floors 24-27 in grey
# and black brick bands, the shaft's corners in rows of black brick. The lobby TRIANGULAR in plan, its entrances on
# Lexington, 42nd and 43rd Streets (the first two three storeys high, 43rd one).
# PLAN and ORIENTATION from OpenStreetMap (way 42500770, (c) OpenStreetMap contributors, ODbL 1.0): the lot's outline,
# its slanted east side; the frame turned with Manhattan's grid (yaw -29.06: -z is "grid north" up Lexington Avenue,
# true north 29 degrees to the west of it), the origin the shaft's axis.
# ESTIMATED: the storey (3.6 m; the ground storey's lobby 8.4 m), the setback tiers' sizes and the shaft's 33 m, the
# light court's place (east) and size, the crown's radii and springings (13 m down to 3.7 m, 7.6 m apart) from
# photographs and Van Alen's elevation as they read, the lobby's outline between its three doors and the lift banks.
# INSIDE (only where the game walks): the lobby, and the observatory of the 71st floor inside the crown, its walls the
# crown's own face where its triangular windows are, reached by ONE lift (`elevator` marker, elevators.js) from the
# lobby in a well through the solid floors; everything else is solid.
#     python3 code/tools/archgen/chrysler.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add
from geom import area2
from shapes import inset_points
from tower import stack, notched_rect, terraced_arches, arch_strip, arch_region, arch_y, sunburst
from osmplan import Site, ATTRIBUTION

D = Doc(); add = D.add
NAME = "chrysler-building"
G = .2

def level(n): return 0.0 if n <= 1 else r4(.4 + 3.6 * (n - 1))   # the floor of storey n over the street (storey 77: 274 m)

# ---- the lot from OSM, in the grid's frame, the origin on the shaft's axis ------------------------------------------
S = Site("chrysler-building", origin=(40.75190, -73.97539), yaw=-29.06)
C0 = (16.0, 27.3)                                       # the shaft's axis in the extract's frame: the lot's middle
LOT = [[r4(x - C0[0]), r4(z - C0[1])] for x, z in S.outline(name="Chrysler Building")]
if area2(LOT) < 0: LOT = LOT[::-1]
XW = min(p[0] for p in LOT); ZN = min(p[1] for p in LOT); ZS = max(p[1] for p in LOT)
def ccw(p): return p if area2(p) > 0 else p[::-1]
def edge_at(pts, x=None, z=None, side=None):
    """where the lot's outline crosses x (or z) on its north/south (west/east) side"""
    hits = []
    for i in range(len(pts)):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % len(pts)]
        if x is not None and min(x0, x1) <= x <= max(x0, x1) and x1 != x0: hits.append(z0 + (z1 - z0) * (x - x0) / (x1 - x0))
        if z is not None and min(z0, z1) <= z <= max(z0, z1) and z1 != z0: hits.append(x0 + (x1 - x0) * (z - z0) / (z1 - z0))
    return (min if side in ("n", "w") else max)(hits)

add("sidewalk", {"type": "box", "width": 78, "length": 77, "height": G, "walked": True, "at": [[4.0, 0, 0, 0]]},
    about="the sidewalks of Lexington Avenue, 42nd and 43rd Streets round the lot")

# ---- the ground storey: the lobby, triangular between its three doors, and the solid round it ----------------------
LOBBY_H = 8.4
XD = 9.5                                                # the side doors' line (east of the shaft's axis: the lift banks between)
def on_n(x): return r4(edge_at(LOT, x=x, side="n"))
def on_s(x): return r4(edge_at(LOT, x=x, side="s"))
LOBBY = [[r4(XW), -4.0], [6.0, on_n(6.0)], [13.0, on_n(13.0)], [13.0, on_s(13.0)], [6.0, on_s(6.0)], [r4(XW), 4.0]]
LOBBY = LOBBY if area2(LOBBY) < 0 else LOBBY[::-1]     # (wound as an enclosure's faces run)
def face_on(plan, test):
    for i in range(len(plan)):
        a, b = plan[i], plan[(i + 1) % len(plan)]
        if test(a, b): return str(i)
F_LEX = face_on(LOBBY, lambda a, b: abs(a[0] - XW) < .01 and abs(b[0] - XW) < .01)
F_43 = face_on(LOBBY, lambda a, b: a[1] < -20 and b[1] < -20)
F_42 = face_on(LOBBY, lambda a, b: a[1] > 20 and b[1] > 20)
BIG = [{"at": 0, "width": 4.5, "sill": 0, "springing": 4.2, "head": {"profile": "flat"}, "glass": False}]
SMALL = [{"at": 0, "width": 4.0, "sill": 0, "springing": 3.0, "head": {"profile": "flat"}, "glass": False}]
add("lobby", {"type": "enclosure", "plan": {"points": LOBBY}, "thickness": .5, "height": LOBBY_H, "interior": True, "openings": [],
              "faces": {F_LEX: BIG, F_42: BIG, F_43: SMALL}, "at": [[0, G, 0, 0]]},
    about="the LOBBY, triangular in plan between its three doors: on Lexington Avenue and 42nd Street under portals three "
          "storeys high, on 43rd Street one storey; red Moroccan marble walls, Siena travertine floor, the mural ceiling")
def portal(a, door, top, shoulder, w=1.0):
    """the black granite frame of an entrance, standing out of the face: a tall pointed slab with the doorway cut in its foot"""
    return [[r4(-a - w), 0], [r4(-a - w), shoulder], [0, top], [r4(a + w), shoulder], [r4(a + w), 0], [a, 0], [a, door], [-a, door], [-a, 0]]
def glazing(a, y0, top, shoulder, w=1.0):
    """the tall glazed screen over the door, its head pointed as the frame's (1.4 m inside it)"""
    k = (top - shoulder) / (a + w); t = top - 1.4 * math.hypot(1, k) / 1.0 + .0
    if t - k * a < y0: a = (t - y0) / k; return [[r4(-a), y0], [r4(a), y0], [0, r4(t)]]   # (the door reaches into the head)
    return [[-a, y0], [a, y0], [a, r4(t - k * a)], [0, r4(t)], [-a, r4(t - k * a)]]
PORTALS = {"portals": ((2.25, 4.2, 12.0, 8.0), [[r4(XW), G, 0, r4(-math.pi / 2)], [9.5, G, on_s(9.5), 0]]),
           "portal 43rd": ((2.0, 3.0, 5.6, 4.0), [[9.5, G, on_n(9.5), r4(math.pi)]])}
for nm, ((a, door, top, sh), places) in PORTALS.items():
    add(nm, {"type": "sweep", "profile": [[r4(-u), v] for u, v in portal(a, door, top, sh)], "path": [[0, 0, -.05], [0, 0, .4]], "step": 1.0, "at": places},
        about="the entrances' frames of black granite: on Lexington and 42nd Street three storeys high, a tall glazed screen "
              "pointed over the doors; on 43rd Street one storey" if nm == "portals" else None)
    add(nm + " glass", {"type": "sweep", "profile": [[r4(-u), v] for u, v in glazing(a, door + .5, top, sh)], "path": [[0, 0, .38], [0, 0, .46]], "step": 1.0, "at": places},
        about="the glazed screens over the doors, steel mullions on dark glass" if nm == "portals" else None)
# the solid ground storey round the lobby: the lot less the lobby, in three pieces (north-west, south-west, east)
def piece(a, b):
    """the lot's outline from point a to point b (both on it, counter-clockwise), closed by the straight line back"""
    n = len(LOT)
    def pos(p):
        for i in range(n):
            q0, q1 = LOT[i], LOT[(i + 1) % n]
            if abs((q1[0] - q0[0]) * (p[1] - q0[1]) - (q1[1] - q0[1]) * (p[0] - q0[0])) < .05 * math.hypot(q1[0] - q0[0], q1[1] - q0[1]) \
               and min(q0[0], q1[0]) - .01 <= p[0] <= max(q0[0], q1[0]) + .01 and min(q0[1], q1[1]) - .01 <= p[1] <= max(q0[1], q1[1]) + .01: return i
    i, j = pos(a), pos(b); out = [a]; k = i
    while k != j:
        k = (k + 1) % n; out.append(LOT[k])
    out.append(b)
    return ccw([p for m, p in enumerate(out) if m == 0 or math.hypot(p[0] - out[m - 1][0], p[1] - out[m - 1][1]) > .05])
def lp(x, z): return min(LOBBY, key=lambda p: math.hypot(p[0] - x, p[1] - z))
PIECES = [min(piece(a, b), piece(b, a), key=lambda q: abs(area2(q)))
          for a, b in ((lp(6, ZN), lp(XW, -4)), (lp(XW, 4), lp(6, ZS)), (lp(13, ZS), lp(13, ZN)))]
GROUND = []
for i, pc in enumerate(PIECES):
    GROUND.append(add(f"ground {i + 1}", {"type": "prism", "plan": {"points": pc}, "height": LOBBY_H, "at": [[0, G, 0, 0]]},
                      about="the ground storey round the lobby (shops, the halls to the lift banks): solid" if i == 0 else None))
LIFT = (2.0, 0.0)                                       # the lift's axis (in the lift banks, its doors north into the lobby)
add("lift banks", {"type": "prism", "plan": {"points": [[-6.0, -12.0], [8.0, -12.0], [8.0, -4.0], [-6.0, -4.0]]}, "height": LOBBY_H,
                   "at": [[0, G, 0, 0], [0, G, 16.0, 0]]},
    about="the lift banks in the lobby's middle, the lift's hall between them")
add("lobby floor", {"type": "prism", "plan": {"points": ccw([p[:] for p in LOBBY])}, "height": .05, "walked": True, "railing": False, "at": [[0, G, 0, 0]]},
    about="the lobby's floor of Siena travertine")
add("lift doors", {"type": "box", "width": 1.3, "length": .08, "height": 2.7,
                   "at": [[x, r4(G + .05), sz * 3.98, 0] for x in (-4.6, -2.6, -.6, 5.4) for sz in (-1, 1)]},
    about="the lift doors in the banks' faces: inlaid wood framed in steel")

# ---- the base, the setbacks, the shaft (tower.stack) ------------------------------------------------------------------
SHAFT_R, SHAFT_T = 1.72, .14
WELL = {"radius": SHAFT_R, "sides": 12, "at": list(LIFT)}
# the light court: the U's recess on the east side, from the 5th floor up (its place and size estimated)
ZC0, ZC1, XC = -7.0, 7.0, 22.0
def u_plan():
    pts = []; inside = False
    for i in range(len(LOT)):
        a, b = LOT[i], LOT[(i + 1) % len(LOT)]
        if not inside: pts.append(a)
        if a[0] > 15 and b[0] > 15 and b[1] != a[1]:
            for zc in sorted((ZC0, ZC1), key=lambda zc: (zc - a[1]) / (b[1] - a[1])):
                t = (zc - a[1]) / (b[1] - a[1])
                if 0 < t < 1:
                    xe = r4(a[0] + (b[0] - a[0]) * t)
                    pts += [[XC, zc], [xe, zc]] if inside else [[xe, zc], [XC, zc]]
                    inside = not inside
    return ccw(pts)
UPLAN = u_plan()
A = min((ccw(inset_points(LOT, d)) for d in (3.0, -3.0)), key=lambda q: abs(area2(q)))   # (the lot 3 m in)
TIERS = [(LOBBY_H, level(5), None, ccw(LOT)),                       # floors 2-4: white marble, the whole lot
         (level(5), level(17), None, UPLAN),                        # to the 16th: the U round the light court
         (level(17), level(19), None, A),                           # 17-18: the first setback
         (level(19), level(24), None, notched_rect(21.5, 25.0)),    # 19-23
         (level(24), level(29), None, notched_rect(20.0, 21.0, 2.0)),   # 24-28: the grey and black bands
         (level(29), level(32), None, notched_rect(19.0, 19.0)),    # 29-31: the podium the radiator caps stand on
         (level(32), level(61), None, notched_rect(16.5, 16.5, 2.2)),   # the shaft, 32-60
         (level(61), level(64), None, notched_rect(13.8, 13.8, 2.6))]   # 61-63: the crown's foot, a Maltese cross
T = stack(add, "tower", TIERS, y0=G, well=WELL,
          about="the tower: the lot built up straight to the 16th floor (a U round the light court above the 4th), set back "
                "at the 16th, 18th, 23rd, 28th and 31st floors to the square shaft, no setback from the 31st to the 60th")
BASE, UBASE, TA, TB, TC, TD, SHAFT, CBASE = T["solid"]
for n in T["solid"]: D.parts[n]["flatRoof"] = True

# the shaft's corners: rows of black brick on the corner piers (the notches' noses)
H31, H61 = level(32), level(61)
add("corner piers", {"type": "box", "width": 2.3, "length": 2.3, "height": r4(H61 - H31), "at": [[r4(sx * (16.5 - 1.15)), r4(G + H31), r4(sz * (16.5 - 1.15)), 0] for sx in (-1, 1) for sz in (-1, 1)]},
    about="the shaft's corners: piers banded with rows of black brick (set in the notch, flush with the faces)")

# ---- the 31st floor: the frieze of hubcaps and the winged radiator caps at the corners -------------------------------
Y31 = G + level(32)
add("hubcap frieze", {"type": "box", "width": 38.3, "length": 38.3, "height": 2.2, "at": [[0, r4(Y31 - 3.4), 0, 0]]},
    about="the frieze of grey and black brick round the 30th floor: stylised cars, their hubcaps and mudguards in steel")
caps = []
for f in range(4):
    yaw = f * math.pi / 2; c, s = math.cos(yaw), math.sin(yaw)
    for i in range(9):
        lx, lz = -15.2 + 3.8 * i, 19.15
        caps.append([r4(lx * c + lz * s), r4(Y31 - 3.2), r4(-lx * s + lz * c), r4(yaw)])
add("hubcaps", {"type": "sweep", "profile": [[r4(.7 * math.cos(2 * math.pi * k / 8)), r4(.9 + .7 * math.sin(2 * math.pi * k / 8))] for k in range(8)],
                "path": [[0, 0, -.05], [0, 0, .16]], "step": 1.0, "at": caps})
add("mudguards", {"type": "sweep", "profile": [[r4(1.05 * math.cos(math.pi * k / 4)), r4(.9 + 1.05 * math.sin(math.pi * k / 4))] for k in range(5)]
                                              + [[r4(.8 * math.cos(math.pi * k / 4)), r4(.9 + .8 * math.sin(math.pi * k / 4))] for k in range(4, -1, -1)],
                  "path": [[0, 0, -.05], [0, 0, .1]], "step": 1.0, "at": caps})
CAPXY = 18.0
add("radiator caps", {"type": "loft", "axis": "y", "sides": 10, "smooth": 2,
                      "sections": [{"s": 0, "a": 1.1, "b": 1.1}, {"s": 1.4, "a": 1.35, "b": 1.35}, {"s": 2.8, "a": 1.0, "b": 1.0}, {"s": 3.6, "a": .5, "b": .5}, {"s": 4.1, "a": .05, "b": .05}],
                      "at": [[r4(sx * CAPXY), r4(Y31), r4(sz * CAPXY), 0] for sx in (-1, 1) for sz in (-1, 1)]},
    about="the radiator caps of a 1929 Chrysler at the 31st floor's corners, in steel, winged as Mercury's helmet")
WING = [[0, 0], [1.0, .35], [2.1, .75], [3.0, 1.3], [3.5, 2.0], [2.7, 1.75], [1.8, 1.55], [.9, 1.35], [0, 1.2]]
wing = [[r4(-u), v] for u, v in WING[::-1]] + [[r4(u), v] for u, v in WING[1:-1]]
add("radiator cap wings", {"type": "sweep", "profile": wing, "path": [[0, 0, -.18], [0, 0, .18]], "step": 1.0, "cantilever": 3.5,
                           "at": [[r4(sx * CAPXY), r4(Y31 + 1.0), r4(sz * CAPXY), r4(math.atan2(sx, sz))] for sx in (-1, 1) for sz in (-1, 1)]},
    about="their wings, spread across the corner and swept up")

# ---- the 61st floor: the eagles -------------------------------------------------------------------------------------
Y61 = G + level(61)
EAGLE = [  # (s along the neck, v, a half-width, b up, b2 down, n): level, the neck stepped in chevrons, the head's crown flat, the beak hooked
    (0, 0, .6, .65, .65, 3), (.5, 0, .6, .65, .65, 3), (.55, 0, .47, .55, .55, 3), (1.0, 0, .58, .62, .62, 3), (1.05, 0, .45, .52, .52, 3),
    (1.5, 0, .56, .6, .6, 3), (1.55, 0, .44, .5, .5, 3), (2.0, 0, .5, .55, .55, 3), (2.3, .1, .64, .55, .72, 4), (2.9, .1, .56, .5, .62, 4),
    (3.2, -.05, .3, .38, .42, 2), (3.5, -.22, .18, .28, .3, 2), (3.72, -.42, .1, .16, .18, 2), (3.82, -.56, .02, .03, .04, 2)]
eagles = []
for sx in (-1, 1):
    for sz in (-1, 1):
        d = math.atan2(sx, sz)
        for t in (-1, 1):
            yaw = d + t * .38
            px, pz = sx * 15.2 + 1.6 * t * math.cos(d), sz * 15.2 - 1.6 * t * math.sin(d)
            eagles.append([r4(px), r4(Y61 + .9), r4(pz), r4(yaw)])
add("eagle plinths", {"type": "box", "width": 2.4, "length": 2.4, "height": .9, "at": [[p[0], r4(Y61), p[2], p[3]] for p in eagles]})
add("eagles", {"type": "loft", "axis": "z", "sides": 8, "smooth": 1, "cantilever": 3.5,
               "sections": [{"s": s, "v": v, "a": a, "b": b, "b2": b2, "n": n} for s, v, a, b, b2, n in EAGLE], "at": eagles},
    about="the eight steel eagles, two at each of the 61st floor's corners, leaning out over the street")

# ---- the crown: seven terraced arches (tower.terraced_arches) and the observatory inside ---------------------------
YB = level(64)                                          # the crown's foot (over the street, without G): floors 61-63 under it
RADII = [r4(13.0 - 1.55 * k) for k in range(7)]
LEG = 2.6                                               # each tier's arch springs this far over where the tier in front meets it
SPRINGS = [r4(YB + .2)]
for k in range(1, 7): SPRINGS.append(r4(SPRINGS[-1] + math.sqrt(RADII[k - 1] ** 2 - RADII[k] ** 2) + LEG))
K_HALL = 3                                              # the observatory: in the 4th tier, over the 3rd tier's arch
RH, R4_ = RADII[K_HALL], RADII[K_HALL + 1]
YF = r4(SPRINGS[K_HALL - 1] + RADII[K_HALL - 1] + .1)   # its floor: just over the 3rd tier's crown (~254 m: the 71st floor's)
HALL_H, HW = 3.8, 5.5                                   # its height; its arms' half width (the 4th arch's at the ceiling)
YC = r4(YF + HALL_H + .2)                               # the observatory's roof: the tiers over it stand on it
def tier(k, prof, y0, about=None, nm=None, path=None):
    return add(nm or f"crown {k + 1}", {"type": "sweep", "profile": prof, "path": path or arch_strip(RADII, k), "step": 2.0,
                                        "at": [[0, r4(G + y0), 0, r4(f * math.pi / 2)] for f in range(4)]}, about=about)
CROWN = []
for k, prof, path, y0 in terraced_arches(RADII, SPRINGS, YB, floor=(YC, K_HALL + 1)):
    if k == K_HALL: continue
    CROWN.append(tier(k, prof, y0, about="the crown: seven tiers of arches on all four faces, each tier two barrels crossing (a "
                                         "groin vault seen from outside), smaller and higher as they climb, each set back behind "
                                         "the one below -- Nirosta stainless steel" if k == 0 else None))
r, s = RH, SPRINGS[K_HALL]
CROWN.append(tier(K_HALL, arch_region(r, s, YB, y1=YF), YB, nm=f"crown {K_HALL + 1}", about="the 4th tier under the observatory's floor"))
CROWN.append(tier(K_HALL, arch_region(r, s, YF, y1=YC, x1=-HW), YF, nm=f"crown {K_HALL + 1} side", about="the 4th tier beside the observatory's arms"))
CROWN.append(tier(K_HALL, arch_region(r, s, YF, y1=YC, x0=HW), YF, nm=f"crown {K_HALL + 1} side 2"))
CROWN.append(tier(K_HALL, arch_region(r, s, YC), YC, nm=f"crown {K_HALL + 1} top", about="the 4th tier's arch over the observatory"))
CROWN.sort(key=lambda n: D.parts[n]["at"][0][1])
add("crown core", {"type": "prism", "plan": {"points": notched_rect(R4_, R4_), "well": WELL}, "height": r4(YF - YB), "walked": True, "railing": False,
                   "at": [[0, r4(G + YB), 0, 0]]},
    about="the crown's floors under the observatory (the Cloud Club's, 66-68): solid, the lift's well through them")
# the observatory: a cross -- the square inside the 5th tier and an arm out to each face of the 4th, its end walls the
# 4th tier's faces, where its triangular windows are real
HALL = [[HW, RH], [-HW, RH], [-HW, R4_], [-R4_, R4_], [-R4_, HW], [-RH, HW], [-RH, -HW], [-R4_, -HW], [-R4_, -R4_], [-HW, -R4_],
        [-HW, -RH], [HW, -RH], [HW, -R4_], [R4_, -R4_], [R4_, -HW], [RH, -HW], [RH, HW], [R4_, HW], [R4_, R4_], [HW, R4_]]
HALL = [[r4(x), r4(z)] for x, z in HALL]
HALL_E = HALL if area2(HALL) < 0 else HALL[::-1]
ends = [str(i) for i in range(len(HALL_E)) if (abs(abs(HALL_E[i][0]) - RH) < .01 and abs(abs(HALL_E[(i + 1) % len(HALL_E)][0]) - RH) < .01)
        or (abs(abs(HALL_E[i][1]) - RH) < .01 and abs(abs(HALL_E[(i + 1) % len(HALL_E)][1]) - RH) < .01)]
hall_ops = [{"at": r4(x), "width": .9, "sill": .9, "springing": 1.0, "head": {"profile": "trigonal", "rise": 2.5}, "glass": True}
            for x in (-4.4, -2.65, -.9, .9, 2.65, 4.4)]
add("observatory", {"type": "enclosure", "plan": {"points": HALL_E}, "thickness": .3, "height": HALL_H, "interior": True,
                    "openings": [], "faces": {f: hall_ops for f in ends}, "at": [[0, r4(G + YF), 0, 0]]},
    about="the OBSERVATORY of the 71st floor (opened 1930): one room inside the crown in the shape of its cross, each "
          "arm's end the crown's face, looking out through triangular windows")
add("observatory roof", {"type": "prism", "plan": {"points": ccw(HALL)}, "height": r4(YC - YF - HALL_H), "flatRoof": True, "at": [[0, r4(G + YF + HALL_H), 0, 0]]})
def lower(k):
    if k == 0: return lambda x: YB
    if k == K_HALL: return lambda x: max(arch_y(RADII[k - 1], SPRINGS[k - 1], x), YC + .1 if abs(x) < HW + .4 else 0)
    return lambda x: arch_y(RADII[k - 1], SPRINGS[k - 1], x)
# the sunbursts: triangular windows round every arch, and the steel rib on its edge
for k in range(7):
    r, s = RADII[k], SPRINGS[k]
    tris = sunburst(r, s, lower(k), spacing=1.45 if r > 6 else 1.2)
    if tris:
        # one outline: the triangles strung on a thin dark line along the rim (a comb), u = -x as a sweep along +z has it
        ang = lambda p: math.atan2(p[1] - s, p[0])
        seq = []
        for tr in sorted(tris, key=lambda t: ang(t[2])):
            b0, b1, ap = sorted(tr[:2], key=ang) + [tr[2]]
            seq += [b0, ap, b1]
        ro = math.hypot(seq[0][0], seq[0][1] - s) + .18
        a0, a1 = ang(seq[0]), ang(seq[-1])
        m = math.ceil(abs(a1 - a0) / (2 * math.acos(1 - .08 / ro)))      # (the line back along the rim: never in under the bases)
        back = [(ro * math.cos(a1 + (a0 - a1) * j / m), s + ro * math.sin(a1 + (a0 - a1) * j / m)) for j in range(m + 1)]
        prof = [[r4(-x), r4(y)] for x, y in seq + back]
        add(f"crown windows {k + 1}", {"type": "sweep", "profile": prof, "path": [[0, 0, r4(r - .03)], [0, 0, r4(r + .06)]], "step": 1.0,
                                       "at": [[0, G, 0, r4(f * math.pi / 2)] for f in range(4)]},
            about="the triangular windows in a sunburst round every arch, their points toward its centre" if k == 0 else None)
    rib = [[r4(-r * math.cos(math.pi * j / 12)), r4(s + r * math.sin(math.pi * j / 12))] for j in range(13)] + \
          [[r4(-(r - .4) * math.cos(math.pi * j / 12)), r4(s + (r - .4) * math.sin(math.pi * j / 12))] for j in range(12, -1, -1)]
    add(f"crown rib {k + 1}", {"type": "sweep", "profile": rib, "path": [[0, 0, r4(r - .05)], [0, 0, r4(r + .14)]], "step": 1.0,
                               "at": [[0, G, 0, r4(f * math.pi / 2)] for f in range(4)]},
        about="the steel rib on each arch's edge" if k == 0 else None)
YTOP = arch_y(RADII[-1], SPRINGS[-1], 0)                # the last arch's crown, ~280 m
add("needle foot", {"type": "column", "radius": 2.4, "height": r4(284.0 - YTOP + .8), "sides": 4, "taper": .6, "at": [[0, r4(G + YTOP - .8), 0, r4(math.pi / 4)]]},
    about="the crown's top, where the needle comes out of it (the roof, 282 m)")
add("needle", {"type": "column", "radius": 1.25, "height": 35.0, "sides": 8, "taper": .03, "at": [[0, r4(G + 284.0), 0, 0]]},
    about="the VERTEX: the needle of stainless steel, assembled inside the crown and raised through it in 1929, to 319 m")
for i, yy in enumerate((290.0, 297.0)):
    rr = 1.25 * (1 - .97 * (yy - 284) / 35)
    add(f"needle ring {i + 1}", {"type": "column", "radius": r4(rr + .3), "height": .6, "sides": 8, "at": [[0, r4(G + yy), 0, 0]]},
        about="rings round the needle's foot" if i == 0 else None)

# ---- the lift: the lobby to the observatory ---------------------------------------------------------------------------
YL, YH = G, G + YF
door = lambda: {"5": [{"at": 0, "width": .8, "sill": 0, "springing": 2.15, "head": {"profile": "flat"}, "glass": False}]}
for nm, ya, yb, f in (("shaft", YL, YL + LOBBY_H, door()), ("shaft 2", YL + LOBBY_H, YH, {}), ("shaft 3", YH, YH + HALL_H, door())):
    add(nm, {"type": "enclosure", "plan": {"sides": 12, "radius": SHAFT_R}, "thickness": SHAFT_T, "height": r4(yb - ya), "openings": [],
             "faces": f, "at": [[LIFT[0], r4(ya), LIFT[1], 0]]},
        about="the lift's shaft, in a well through every solid floor from the lobby to the observatory" if nm == "shaft" else None)
add("elevator", {"type": "marker", "role": "elevator", "at": [[LIFT[0], YL, LIFT[1], math.pi / 2]],
                 "data": {"ys": [r4(YL), r4(YH)], "door": r4(SHAFT_R * math.cos(math.pi / 12)), "wall": SHAFT_T, "shaft": [-1.2, 1.2, -.8, .8], "speed": 5}},
    about="the lift: its car in the lobby, its doors north into the lift hall; it stops there and at the observatory -- "
          "the game's (elevators.js); 1930's cars ran at about 5 m/s")

TOP = G + 284.0 + 35.0
D.build.sort(key=lambda n: min(p[1] for p in D.parts[n]["at"]) if D.parts[n].get("at") else 0)
D.first(["sidewalk"])
for n in ["eagles", "radiator cap wings", "observatory roof"]:
    D.build.remove(n); D.build.append(n)
for n in [n for n in D.build if n.startswith("crown ") and n[6:7].isdigit() and (int(n[6:7]) > K_HALL + 1 or n.endswith("top"))] + \
         [n for n in D.build if n.startswith("crown windows") or n.startswith("crown rib")] + ["needle foot", "needle", "needle ring 1", "needle ring 2"]:
    D.build.remove(n); D.build.append(n)
D.write(f"assets/architecture/{NAME}.json", "Chrysler Building",
        "THE CHRYSLER BUILDING, New York (William Van Alen, 1928-30): 77 storeys over the whole trapezoidal lot at Lexington "
        "Avenue and 42nd Street, straight up to the 16th floor (a U round the light court), set back at the 16th, 18th, 23rd, "
        "28th and 31st floors to the square shaft of white brick, its corners banded in black; winged radiator caps over a "
        "frieze of hubcaps at the 31st floor, eight steel eagles at the 61st; the crown of Nirosta steel, seven terraced "
        "arches crossing as groin vaults, each pierced by a sunburst of triangular windows, and the needle to %.0f m. The "
        "triangular lobby with its doors on Lexington, 42nd and 43rd Streets; one lift to the 71st floor's observatory inside "
        "the crown. Lot and orientation from OpenStreetMap, %s (turned to Manhattan's grid: -z up Lexington Avenue, true "
        "north 29 degrees west of it). (code/tools/archgen/chrysler.py)" % (TOP, ATTRIBUTION), era="1928-1930", region="United States")
STEEL = CROWN + [n for n in D.parts if n.startswith("crown rib") or n.startswith("needle")] + ["hubcaps", "mudguards", "radiator caps", "radiator cap wings", "eagles", "observatory roof", "lift doors"]
WINDOWS = [n for n in D.parts if n.startswith("crown windows")]
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Chrysler Building", "building": f"architecture/{NAME}",
    "_about": "The Chrysler Building (code/tools/archgen/chrysler.py): white brick with the windows in strips over dark spandrels, "
              "black granite at the foot and white marble over it, grey and black brick bands on floors 24-28 and on the "
              "shaft's corners, Nirosta stainless steel crown, needle, eagles and caps; inside red marble and travertine.",
    "stone": {"color": "#e9e6de", "accent": "#c9c5bc", "pat": "plaster"},
    "rules": [
        {"parts": WINDOWS, "color": "#1f242a", "accent": "#161a1e", "pat": "plaster", "_about": "the dark glass"},
        {"parts": ["observatory", "observatory roof"], "side": "in", "color": "#d9d4c8", "accent": "#c6c0b2", "pat": "plaster", "_about": "the observatory inside"},
        {"parts": ["observatory"], "pattern": "roofs/sheet metal", "palette": "chrysler-steel", "moss": False, "_about": "its outer face: the crown's steel"},
        {"parts": ["lobby", "lobby floor"], "surface": "floor", "pattern": "floors/flagstones", "palette": "travertine", "_about": "the lobby's Siena travertine floor"},
        {"parts": ["lobby", "lift banks"] + [n for n in D.parts if n.startswith("shaft")], "side": "in", "pattern": "stone/marble",
         "palette": ["#8a3b2c", "#6e2a20", "#b5654a", "#4a1c14"], "_about": "the lobby's red Moroccan marble"},
        {"parts": ["lift banks"], "pattern": "stone/marble", "palette": ["#8a3b2c", "#6e2a20", "#b5654a", "#4a1c14"], "_about": "the lift banks' marble"},
        {"parts": [n for n in D.parts if n.startswith("shaft")], "color": "#5a3a26", "accent": "#3e2718", "pat": "plaster", "_about": "the lift's inlaid wood"},
        {"parts": STEEL, "pattern": "roofs/sheet metal", "palette": "chrysler-steel", "moss": False, "_about": "the stainless steel"},
        {"parts": ["hubcap frieze"], "pattern": "stone/striped courses", "palette": ["#2b2e33", "#8d9095", "#1c1e21", "#55595f"], "moss": False, "_about": "the frieze's grey and black brick"},
        {"parts": ["corner piers"], "pattern": "stone/striped courses", "palette": ["#8d9095", "#e4e1d9", "#6c7076", "#c9c5bc"], "moss": False, "_about": "grey and black brick"},
        {"parts": ["portals glass", "portal 43rd glass", "observatory glass"], "pattern": "materials/curtain wall", "palette": ["#2a3038", "#1c2026", "#9aa1a8", "#6b737b"], "moss": False, "_about": "dark glass in steel mullions"},
        {"parts": ["portals", "portal 43rd"], "pattern": "stone/granite", "palette": "charcoal", "moss": False, "_about": "the portals' black granite"},
        {"parts": GROUND + ["lobby", BASE], "side": "out", "below": 4.2, "pattern": "stone/granite", "palette": "charcoal", "moss": False, "_about": "black granite at the foot"},
        {"parts": GROUND + ["lobby"], "side": "out", "pattern": "stone/marble", "palette": ["#eeece6", "#d9d6ce", "#f6f4ef", "#c3c0b8"], "moss": False, "_about": "white Georgia marble, floors 2-4"},
        {"parts": ["crown core", f"crown {K_HALL + 1}"], "surface": "floor", "pattern": "floors/checker", "palette": ["#d8d2c4", "#2b2e33", "#bdb6a6", "#1c1e21"], "_about": "the observatory's floor"},
        {"surface": "floor", "pattern": "stone/pebbles", "palette": "gravel", "_about": "the setbacks' roofs; the sidewalk"},
        {"parts": [BASE], "surface": "ceiling", "color": "#e8dcb8", "accent": "#d6c79c", "pat": "plaster", "_about": "the lobby's ceiling: the pale mural's ground"},
        {"parts": [BASE], "side": "out", "pattern": "materials/office windows", "palette": ["#eeece6", "#2c3138", "#4a4f56", "#d9d6ce"], "moss": False, "_about": "white Georgia marble, floors 2-4, its windows"},
        {"parts": [TC], "side": "out", "pattern": "materials/office windows", "palette": ["#e2dfd7", "#2c3138", "#4c5056", "#9a9ca0"], "moss": False, "_about": "floors 24-28: white brick piers over grey and black spandrel bands"},
        {"parts": [UBASE, TA, TB, TD, SHAFT, CBASE], "side": "out", "pattern": "materials/office windows", "palette": "chrysler-brick", "moss": False, "_about": "white brick, the windows in strips"},
        {"pattern": "stone/plaster", "palette": "plaster-white"}]})
print(NAME, "top %.1f" % TOP, "springs", SPRINGS, "hall floor", YF, "crown top %.1f" % YTOP, "parts", len(D.parts), "lobby faces", F_LEX, F_42, F_43, "hall windows", len(hall_ops),
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
