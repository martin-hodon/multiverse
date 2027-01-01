# THE MEENAKSHI TEMPLE, Madurai: the temple of Meenakshi and Sundareswarar, rebuilt by the Nayaks (16th-17th century) on
# its Pandya core, on OpenStreetMap's plan ((c) OpenStreetMap contributors, ODbL 1.0; code/tools/archgen/osm/meenakshi.json):
# the OUTER WALL (OSM: 268 x 232 m; published ~254 x 237) turned ~14 degrees off the compass, and in it the four great
# GOPURAMS at their mapped places -- not on the wall's middles: the east and west on the Sundareswarar shrine's axis,
# the north and south west of the middle -- their heights the published ones (south 52 m, 1559; east 49, west 47,
# north 49), nine storeys each. Inside: the THIRD PRAKARA's wall on OSM's line, its five-storey gopurams (Swami Sannadhi
# east, Chinna Mottai north, the west one, Kadaka at Meenakshi's west door, Nadukkattu between the shrines -- the OSM
# outlines and heights, ~20-22 m) and the seven-storey CHITRA gopuram on the Amman approach; two three-storey gopurams at
# the shrines' own doors; the SUNDARESWARAR SHRINE (OSM's 103 x 79 m block) and MEENAKSHI'S (73 x 53 m), each a walled
# block with a roofed pillared corridor round its inner prakara, the sanctum on its moulded base under its GILDED
# VIMANA; the GOLDEN LOTUS TANK (Potramarai Kulam, 50 x 37 m: 165 x 120 ft) stepped down all round to its water, the
# gilded lotus in it, the roofed colonnade round it; the HALL OF A THOUSAND PILLARS on its OSM outline (73 x 74 m),
# 985 pillars and the Nataraja shrine at its head; the MEENAKSHI NAYAKKAR MANDAPAM (six rows of pillars) and the
# ASHTA SHAKTI MANDAPAM, its vaulted porch through the east wall, the way in to Meenakshi's shrine; the flagstaff and
# Nandi before Sundareswarar. The gopurams are dravida.py's `gopuram` (granite base and gateway passage, storeys of
# pilastered stucco walls with the central bhadra and its window, the kapota, the hara of kutas and shalas, the painted
# stucco figures standing in its gaps, the barrel-vaulted crown with its gables and kalashas), their aedicules and
# figures instanced across all fourteen towers (GopuramKit).
# Frame: x along the compound's east-west axis (OSM's east turned 13.8 degrees), z south, the outer wall's middle at 0.
#     python3 code/tools/archgen/meenakshi.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, tiles, split, yaw_along, onion_h
from osmplan import Site, ATTRIBUTION
import dravida as dv

D = Doc(); add = D.add
NAME = "meenakshi"
G = {k: [] for k in ("doors", "koshtas", "ashta", "granite", "floors", "walls", "roofs", "ceilings", "pillars", "shafts", "gold", "dark", "water", "paint", "stucco", "stucco2",
                     "cornices", "kutas", "kuta roofs", "shalas", "shala roofs", "crowns", "gables", "hollows", "pilasters", "plaster")}

# ---- the plan from OSM ---------------------------------------------------------------------------------------------------
S = Site(NAME, yaw=13.8)
_w = [f for f in S.features if f.id == 21232993][0]
OX = (min(p[0] for p in _w.outer) + max(p[0] for p in _w.outer)) / 2
OZ = (min(p[1] for p in _w.outer) + max(p[1] for p in _w.outer)) / 2
def feat(i): return [f for f in S.features if f.id == i][0]
def rect(i):
    f = feat(i); xs = [p[0] - OX for p in f.outer]; zs = [p[1] - OZ for p in f.outer]
    return min(xs), min(zs), max(xs), max(zs)
def ctr(i):
    x0, z0, x1, z1 = rect(i); return (x0 + x1) / 2, (z0 + z1) / 2
WX, WZ = 133.5, 116.0                                          # the outer wall's half sizes (OSM: 267 x 232)
INNER = [[r4(p[0] - OX), r4(p[1] - OZ)] for p in feat(782481294).outer]   # the third prakara's wall
SUND = rect(782481297); MEEN = rect(782481296); MEEN = (MEEN[0], SUND[3], MEEN[2], MEEN[3])   # (OSM's two blocks overlap 2 m: one wall between them)
TPH = rect(782481290); NAYAK = rect(1473606100); TANKW = rect(97228217)

# ---- the gopurams ------------------------------------------------------------------------------------------------------
KIT = dv.GopuramKit()
GOP = {}                                                       # name: (footprint rect, top)
def gop(key, c, L0, D0, yaw, H, n, about=None, **kw):
    top, g = dv.gopuram(add, key, (c[0], c[1], yaw), L0, D0, H, n, KIT, about=about, **kw)
    G["granite"] += g["granite"] + g["passage"] + g["koshta figures"]; G["pilasters"] += g["pilasters"]; G["koshtas"] += g["koshtas"]; G["doors"] += g["doors"]
    G["stucco" if n % 2 else "stucco2"] += g["walls"]; G["stucco2" if n % 2 else "stucco"] += g["bhadras"]
    G["cornices"] += g["cornices"]; G["dark"] += g["windows"] + g["hollows"]; G["crowns"] += g["crown"]; G["gables"] += g["gables"]
    G["gold"] += g["kalashas"]
    hx, hz = (L0 / 2, D0 / 2) if abs(math.sin(yaw)) < .5 else (D0 / 2, L0 / 2)
    GOP[key] = ((c[0] - hx, c[1] - hz, c[0] + hx, c[1] + hz), top)
    return top
E, W, N_, S_ = ctr(361273931), ctr(361273932), ctr(361273929), ctr(361273930)
gop("south gopuram", (S_[0], WZ - .5), 33.9, 17.0, 0.0, 52.0, 9,
    about="the SOUTH GOPURAM (1559), the tallest, 52 m, nine storeys: its granite base and the gateway through it")
gop("east gopuram", (WX - .5, E[1]), 34.9, 19.0, Q, 49.0, 9, about="the EAST GOPURAM (Raja gopuram), the oldest (13th century, raised by the Nayaks), 49 m")
gop("west gopuram", (-WX + .5, W[1]), 32.5, 17.0, -Q, 47.0, 9, about="the WEST GOPURAM, 47 m")
gop("north gopuram", (N_[0], -WZ + .5), 34.2, 19.0, math.pi, 49.0, 9,
    about="the NORTH GOPURAM (the Mottai gopuram, begun in 1564, finished only in 1878), 49 m")
gop("chitra gopuram", ctr(782520826), 23.2, 13.2, Q, 36.0, 7, about="the CHITRA GOPURAM, seven storeys, on the way from the Ashta Shakti Mandapam to the tank")
gop("swami sannadhi gopuram", ctr(782520823), 12.5, 8.9, Q, 21.0, 5, about="the Swami Sannadhi gopuram: the third prakara's east gate, on Sundareswarar's axis")
gop("chinna mottai gopuram", ctr(782520820), 16.4, 10.5, math.pi, 22.0, 5, about="the Chinna Mottai gopuram, the third prakara's north gate")
gop("inner west gopuram", ctr(782520821), 15.0, 10.1, -Q, 22.0, 5, about="the third prakara's west gate")
gop("kadaka gopuram", (-104.0, ctr(782520825)[1]), 14.4, 9.6, -Q, 20.0, 5, about="the KADAKA GOPURAM, west of Meenakshi's shrine")
gop("nadukkattu gopuram", ctr(782520822), 13.6, 7.8, 0.0, 22.0, 5, about="the NADUKKATTU (Idaikattu) gopuram between the two shrines")
gop("sundareswarar gopuram", (0.3, -17.4), 8.0, 5.0, Q, 13.0, 3, about="the three-storey gopuram at the door of Sundareswarar's inner prakara")
gop("amman sannadhi gopuram", (-33.2, ctr(782520827)[1]), 8.0, 5.0, Q, 12.5, 3, about="the three-storey gopuram at the door of Meenakshi's shrine")
KG = KIT.emit(add, "gopuram", about="the HARA of every gopuram: kutas on the corners and shalas along the storeys' edges, and the painted STUCCO FIGURES "
              "standing between them -- gods, goddesses, guardians, yalis -- instanced over all twelve towers")
G["kutas"] += KG["kutas"]; G["kuta roofs"] += KG["kuta roofs"]; G["shalas"] += KG["shalas"]; G["shala roofs"] += KG["shala roofs"]; G["cornices"] += KG["cornices"]
FIGS = KG["figures"]

# ---- walls along lines, with gaps where a gopuram or an opening stands ------------------------------------------------------
WALLS = {}
def wall_line(key, a, b, h, t, holes, inward=None):
    """a wall on the line a -> b less where it passes through the holes (rects); returns the kept runs [(p, q)]"""
    L = math.dist(a, b); dx, dz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    cut = []
    for (x0, z0, x1, z1) in holes:
        ts = []
        for k in range(201):                          # (sample: the lines are near the axes, the holes rectangles)
            tt = L * k / 200; x, z = a[0] + dx * tt, a[1] + dz * tt
            if x0 - t / 2 < x < x1 + t / 2 and z0 - t / 2 < z < z1 + t / 2: ts.append(tt)
        if ts: cut.append((min(ts), max(ts)))
    cut.sort(); runs, s0 = [], 0.0
    for c0, c1 in cut:
        if c0 > s0 + .3: runs.append((s0, c0))
        s0 = max(s0, c1)
    if L > s0 + .3: runs.append((s0, L))
    yaw = yaw_along(dx, dz)
    for s0, s1 in runs:
        WALLS.setdefault((r4(s1 - s0), h, t), []).append([r4(a[0] + dx * (s0 + s1) / 2), 0, r4(a[1] + dz * (s0 + s1) / 2), r4(yaw)])
    return [((a[0] + dx * s0, a[1] + dz * s0), (a[0] + dx * s1, a[1] + dz * s1)) for s0, s1 in runs]
GR = [v[0] for v in GOP.values()]
ASHTA = (WX - 1.5, 38.0, NAYAK[2], 54.0)        # the Ashta Shakti Mandapam: through the east wall
OUTER = [(-WX, -WZ), (WX, -WZ), (WX, WZ), (-WX, WZ)]
for i in range(4): wall_line("outer", OUTER[i], OUTER[(i + 1) % 4], 8.0, 2.4, GR + [ASHTA])
CHITRA_WAY = (38.0, 45.0, 50.0, 55.5); SOUTH_WAY = (-28.0, 93.0, -20.0, 102.0)
INNER_RUNS = []
for i in range(len(INNER)):
    INNER_RUNS += wall_line("inner", INNER[i], INNER[(i + 1) % len(INNER)], 7.0, 1.6, GR + [CHITRA_WAY, SOUTH_WAY])
for i, ((w, h, t), ps) in enumerate(sorted(WALLS.items())):
    add(f"wall {i + 1}", {"type": "box", "width": w, "length": t, "height": h, "at": ps},
        about="the walls: the outer wall (OSM's line, 8 m) and the third prakara's (7 m), broken by the gopurams" if i == 0 else None)
    G["walls"].append(f"wall {i + 1}")
WALLS.clear()

# ---- the paving ------------------------------------------------------------------------------------------------------------
TL, TW = 50.0, 37.0
TX, TZ = (TANKW[0] + TANKW[2]) / 2, (TANKW[1] + TANKW[3]) / 2
TANK = (TX - TL / 2, TZ - TW / 2, TX + TL / 2, TZ + TW / 2)
pav = split(tiles(-WX + 1.2, -WZ + 1.2, WX - 1.2, WZ - 1.2, [TANK]), 34.0)
PAV = D.slabs("paving", pav, 0, h=.12, about="the courts' granite paving", walked=True)
G["floors"] += PAV

# ---- pillars: a sculpted shaft (its figures painted on) and the bracket capital, 24 triangles each ---------------------------
PIL = {}
def pillars(key, pts, h, w=.62):
    PIL.setdefault((key, r4(h), r4(w)), []).extend(pts)
def emit_pillars():
    for (key, h, w), pts in sorted(PIL.items()):
        add(f"{key} pillars", {"type": "box", "width": w, "length": w, "height": r4(h - .4), "at": pts},
            about=f"the {key}'s pillars, each carved with figures" if key else None)
        add(f"{key} brackets", {"type": "box", "width": r4(w * 2.2), "length": r4(w * 1.1), "height": .4, "at": [[p[0], r4(p[1] + h - .4), p[2], r4(p[3])] for p in pts]})
        G["shafts"].append(f"{key} pillars"); G["pillars"].append(f"{key} brackets")
def roof(key, rects, y, t=.45, about=None, ceiling=True):
    names = D.slabs(f"{key} roof", split(rects, 20.0), y, h=t, about=about, flatRoof=True)
    G["roofs"] += names
    if ceiling: G["ceilings"] += names
    return names
def floor(key, rects, y, about=None):
    names = D.slabs(f"{key} floor", split(rects, 20.0), .12, h=r4(y - .12), about=about, walked=True)
    G["floors"] += names
    return names

# ---- the Hall of a Thousand Pillars --------------------------------------------------------------------------------------------
x0, z0, x1, z1 = TPH
hx = (x0 + x1) / 2
HF, HH = .6, 5.0
floor("thousand pillar hall", [(x0, z0, x1, z1)], HF, about="the HALL OF A THOUSAND PILLARS (Ayiram Kaal Mandapam, 1569) on its OSM outline: its floor")
add("thousand pillar hall steps", {"type": "box", "width": 14.0, "length": 1.2, "height": .3, "at": [[r4(hx), .12, r4(z1 + .55), 0]]})
G["floors"].append("thousand pillar hall steps")
pts = []
cols = [hx + sx * (1.9 + i * 2.18) for i in range(16) for sx in (-1, 1)]
rows = [z0 + 1.2 + j * (z1 - z0 - 2.4) / 31 for j in range(32)]
for j, zz in enumerate(rows):
    for xx in cols:
        if abs(xx - hx) < 7.0 and j < 6: continue              # (the Nataraja shrine at the hall's head)
        pts.append([r4(xx), HF, r4(zz), 0])
pts.sort(key=lambda p: (-p[0], p[2]))
east = [p for p in pts if abs(p[0] - max(q[0] for q in pts)) < .01]
for p in [east[15], east[16], east[17]]: pts.remove(p)         # (the east door, from the outer court)
assert len(pts) == 985, len(pts)
pillars("thousand pillar hall", pts, HH)
YH = 2.4                                                       # the rearing yalis carved on the aisle's pillars, facing across it
yal = [[r4(hx + sx * (1.9 - .31 - .13)), HF, r4(zz), r4(-sx * Q)] for j, zz in enumerate(rows) if j >= 6 for sx in (-1, 1)]
add("thousand pillar hall yalis", {"type": "sweep", "profile": dv.figure_outline("beast", YH), "path": [[0, 0, -.13], [0, 0, .13]], "step": 1.0, "at": yal},
    about="the yalis rearing on the pillars along the aisle")
G["shafts"].append("thousand pillar hall yalis")
roof("thousand pillar hall", [(x0 - .4, z0 - .4, x1 + .4, z1 + .4)], HF + HH, about="its flat roof, the painted ceiling under it")
SH = (hx - 6.0, z0 + .6, hx + 6.0, z0 + 12.0)
add("nataraja shrine", {"type": "box", "width": 12.0, "length": 11.4, "height": r4(HH), "at": [[r4(hx), HF, r4((SH[1] + SH[3]) / 2), 0]]},
    about="the Nataraja shrine at the hall's head")
add("nataraja door", {"type": "box", "width": 2.0, "length": .1, "height": 3.2, "at": [[r4(hx), HF, r4(SH[3] + .05), 0]]})
G["plaster"].append("nataraja shrine"); G["dark"].append("nataraja door")

# ---- the Meenakshi Nayakkar Mandapam and the Ashta Shakti Mandapam (the way in to Meenakshi's shrine) ------------------------------
nx0, nz0, nx1, nz1 = NAYAK
NX0, NX1 = GOP["chitra gopuram"][0][2] + .3, WX - 1.2
nzc = (nz0 + nz1) / 2
floor("nayakkar mandapam", [(NX0, nz0 + 1.0, NX1, nz1 - 1.0)], .45, about="the MEENAKSHI NAYAKKAR MANDAPAM: six rows of pillars")
pts = [[r4(NX0 + 1.6 + i * (NX1 - NX0 - 3.2) / 18), .45, r4(nzc + sz * dz), 0] for i in range(19) for sz in (-1, 1) for dz in (2.8, 7.6, 12.4)]
pillars("nayakkar mandapam", pts, 6.2)
roof("nayakkar mandapam", [(NX0, nz0 + .6, NX1 + 1.2, nz1 - .6)], 6.65)
ax0, az0, ax1, az1 = ASHTA
floor("ashta shakti mandapam", [(WX - 1.2, az0, ax1, az1)], .45, about="the ASHTA SHAKTI MANDAPAM: the porch through the east wall, the eight Shaktis on its pillars")
pts = [[r4(WX + .6 + i * 3.1), .45, r4((az0 + az1) / 2 + sz * 4.6), 0] for i in range(4) for sz in (-1, 1)]
pillars("ashta shakti", pts, 5.6, w=.9)
add("ashta shakti walls", {"type": "box", "width": r4(ax1 - WX + 1.2), "length": 1.0, "height": 5.6, "at": [[r4((WX - 1.2 + ax1) / 2), .45, r4(z), 0] for z in (az0 + .5, az1 - .5)]})
G["walls"].append("ashta shakti walls")
add("ashta shakti vault", {"type": "loft", "axis": "x", "sides": 14, "half": True, "at": [[r4((WX - 1.2 + ax1) / 2), 6.05, r4((az0 + az1) / 2), 0]],
                           "sections": [{"s": r4(-(ax1 - WX + 1.2) / 2), "u": 0, "v": 0, "a": r4((az1 - az0) / 2), "b": 3.2},
                                        {"s": r4((ax1 - WX + 1.2) / 2), "u": 0, "v": 0, "a": r4((az1 - az0) / 2), "b": 3.2}]},
    about="its vaulted roof, painted inside")
G["plaster"].append("ashta shakti vault")
add("ashta shakti step", {"type": "box", "width": 1.0, "length": 12.0, "height": .22, "walked": True, "at": [[r4(ax1 + .5), 0, r4((az0 + az1) / 2), 0]]})
G["floors"].append("ashta shakti step")
_ga, _gb = (az1 - az0) / 2 + .5, 3.2 + .9                       # (the gable: the vault's half-ellipse grown, drawn up to a point at its crown)
_gp = [[r4(_ga * math.cos(math.pi * j / 24)), r4(_gb * math.sin(math.pi * j / 24))] for j in range(25)]
add("ashta shakti gable", {"type": "sweep", "profile": _gp, "path": [[0, 0, -.05], [0, 0, .45]], "step": 1.0, "at": [[r4(ax1 - .1), 6.05, r4((az0 + az1) / 2), Q]]},
    about="the sculpted gable over its entrance, painted")
G["ashta"].append("ashta shakti gable")
ks_ = [[r4(WX - 1.2 + (ax1 - WX + 1.2) * (i + .5) / 5), 9.2, r4((az0 + az1) / 2), 0] for i in range(5)]
add("ashta shakti finial feet", {"type": "column", "radius": .45, "height": .5, "sides": 8, "at": ks_})
add("ashta shakti finials", {"type": "dome", "radius": .7, "thickness": 0, "sides": 8, "head": {"profile": "onion", "bulge": 1.35, "neck": .5},
                             "at": [[p[0], r4(p[1] + .5), p[2], 0] for p in ks_]}, about="the small gilded finials on its ridge")
G["gold"] += ["ashta shakti finial feet", "ashta shakti finials"]

# ---- the Golden Lotus Tank ---------------------------------------------------------------------------------------------------
NS, SR, ST = 6, .45, .5
steps = {}
for k in range(NS):
    L, Wd = TL - 2 * ST * k, TW - 2 * ST * k
    top, bot = .12 - SR * k, -SR * NS - .4
    h = r4(top - bot)
    for (cx, cz, w, l) in ((TX, TZ - Wd / 2 + ST / 2, L, ST), (TX, TZ + Wd / 2 - ST / 2, L, ST),
                           (TX - L / 2 + ST / 2, TZ, ST, Wd - 2 * ST), (TX + L / 2 - ST / 2, TZ, ST, Wd - 2 * ST)):
        steps.setdefault((r4(w), r4(l), h), []).append([r4(cx), r4(bot), r4(cz), 0])
for i, ((w, l, h), ps) in enumerate(sorted(steps.items())):
    add(f"tank steps {i + 1}", {"type": "box", "width": w, "length": l, "height": h, "walked": True, "at": ps},
        about="the GOLDEN LOTUS TANK (Potramarai Kulam, 50 x 37 m): its granite steps down all round to the water" if i == 0 else None)
    G["floors"].append(f"tank steps {i + 1}")
WL, WW = TL - 2 * ST * NS, TW - 2 * ST * NS
add("tank bed", {"type": "box", "width": r4(WL), "length": r4(WW), "height": .3, "at": [[r4(TX), r4(-SR * NS - .4), r4(TZ), 0]]})
add("tank water", {"type": "box", "width": r4(WL + .1), "length": r4(WW + .1), "height": .02, "at": [[r4(TX), -2.0, r4(TZ), 0]]}, about="its water")
G["granite"].append("tank bed"); G["water"].append("tank water")
add("golden lotus pedestal", {"type": "column", "radius": .7, "height": 2.4, "sides": 12, "at": [[r4(TX), r4(-SR * NS - .1), r4(TZ), 0]]})
add("golden lotus petals", {"type": "dome", "radius": 2.2, "thickness": 0, "sides": 16, "head": {"profile": "onion", "bulge": 1.0, "neck": .2}, "stretch": [1, .45, 1],
                            "at": [[r4(TX), r4(-SR * NS + 2.3), r4(TZ), 0]]}, about="the gilded lotus standing in its middle")
add("golden lotus bud", {"type": "dome", "radius": .9, "thickness": 0, "sides": 12, "head": {"profile": "onion", "bulge": 1.2, "neck": .4},
                         "at": [[r4(TX), r4(-SR * NS + 2.7), r4(TZ), 0]]})
add("golden lotus mast", {"type": "column", "radius": .1, "height": 3.0, "sides": 8, "at": [[r4(TX), r4(-SR * NS + 3.6), r4(TZ), 0]]})
G["granite"].append("golden lotus pedestal"); G["gold"] += ["golden lotus petals", "golden lotus bud", "golden lotus mast"]
# the colonnade round it: a floor, two rows of pillars, the roof (its ceiling painted), open to the steps
CO = 5.0
ring = tiles(TANK[0] - CO, TANK[1] - CO, TANK[2] + CO, TANK[3] + CO, [TANK])
floor("tank colonnade", ring, .4, about="the colonnade round the tank: its floor")
pts = []
for (a, b, c, d) in ((TANK[0] - CO, TANK[1] - CO, TANK[2] + CO, TANK[1]), (TANK[0] - CO, TANK[3], TANK[2] + CO, TANK[3] + CO)):
    n = int((c - a) // 3.2)
    for i in range(n + 1):
        for zz in (b + .6, d - .6): pts.append([r4(a + .6 + i * (c - a - 1.2) / n), .4, r4(zz), 0])
for (a, c) in ((TANK[0] - CO, TANK[0]), (TANK[2], TANK[2] + CO)):
    n = int((TANK[3] - TANK[1]) // 3.2)
    for i in range(1, n):
        for xx in (a + .6, c - .6): pts.append([r4(xx), .4, r4(TANK[1] + i * (TANK[3] - TANK[1]) / n), 0])
pillars("tank colonnade", pts, 4.6)
roof("tank colonnade", tiles(TANK[0] - CO - .3, TANK[1] - CO - .3, TANK[2] + CO + .3, TANK[3] + CO + .3, [(TANK[0] + .3, TANK[1] + .3, TANK[2] - .3, TANK[3] - .3)]), 5.0)

# ---- the two shrines: walled blocks, a roofed pillared corridor round the inner prakara, the sanctum and its gilded vimana --------
def shrine(key, R, inner, sanct, gates, vim, inner_skip=(), outer_skip=(), about=None):
    """R the block (x0, z0, x1, z1); `inner` the inner prakara's wall rect; the corridor between them roofed on a row
    of pillars down its middle; `gates`: openings (rects) in both walls; `sanct` (x, z, w): the sanctum"""
    x0, z0, x1, z1 = R
    corners = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    for i in range(4):
        if i in outer_skip: continue
        wall_line(key, corners[i], corners[(i + 1) % 4], 8.5, 1.4, gates + GR)
    a0, b0, a1, b1 = inner
    ic = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    for i in range(4):
        if i in inner_skip: continue
        wall_line(key, ic[i], ic[(i + 1) % 4], 6.2, 1.2, gates + GR)
    for i, ((w, h, t), ps) in enumerate(sorted(WALLS.items())):
        add(f"{key} wall {i + 1}", {"type": "box", "width": w, "length": t, "height": h, "at": ps}, about=about if i == 0 else None)
        G["walls"].append(f"{key} wall {i + 1}")
    WALLS.clear()
    rr = tiles(x0 + .7, z0 + .7, x1 - .7, z1 - .7, [(a0 - .6, b0 - .6, a1 + .6, b1 + .6)])
    floor(f"{key} corridor", rr, .3)
    roof(f"{key} corridor", tiles(x0 + .7, z0 + .7, x1 - .7, z1 - .7, [(a0 + .6, b0 + .6, a1 - .6, b1 - .6)]), 6.2)
    pts = []
    for (p, q) in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        # (the middle line of the corridor along this side)
        if p[1] == q[1]:
            zz = (p[1] + (b0 if abs(p[1] - z0) < .1 else b1)) / 2
            n = int(abs(q[0] - p[0]) // 3.6)
            for i in range(1, n): pts.append([r4(min(p[0], q[0]) + i * abs(q[0] - p[0]) / n), .3, r4(zz), 0])
        else:
            xx = (p[0] + (a0 if abs(p[0] - x0) < .1 else a1)) / 2
            n = int(abs(q[1] - p[1]) // 3.6)
            for i in range(1, n): pts.append([r4(xx), .3, r4(min(p[1], q[1]) + i * abs(q[1] - p[1]) / n), 0])
    keep = [p for p in pts if not any(g[0] - .8 < p[0] < g[2] + .8 and g[1] - .8 < p[2] < g[3] + .8 for g in GR + gates)]
    pillars(f"{key} corridor", keep, 5.9)
    # the inner prakara: paved, the sanctum on its moulded base, its walls, the gilded vimana over them
    floor(f"{key} prakara", [(a0 + .6, b0 + .6, a1 - .6, b1 - .6)], .3)
    sx, sz, sw = sanct
    G["granite"] += dv.adhishthana(add, f"{key} sanctum base", sx, .3, sz, sw, sw, 1.4, about=f"the {key} sanctum: its moulded base")
    add(f"{key} sanctum", {"type": "box", "width": r4(sw - .4), "length": r4(sw - .4), "height": 6.0, "at": [[r4(sx), 1.7, r4(sz), 0]]})
    G["plaster"].append(f"{key} sanctum")
    G["pilasters"] += dv.pilasters(add, f"{key} sanctum pilasters", sx, sz, sw - .4, sw - .4, 1.7, 5.6, every=2.0, pw=.4, skip=lambda k, u: k == 2 and abs(u) < 1.2)
    add(f"{key} sanctum door", {"type": "box", "width": .1, "length": 1.8, "height": 3.0, "at": [[r4(sx + (sw - .4) / 2 + .04), 1.7, r4(sz), 0]]})
    G["dark"].append(f"{key} sanctum door")
    add(f"{key} sanctum cornice", {"type": "box", "width": r4(sw + .4), "length": r4(sw + .4), "height": .5, "at": [[r4(sx), 7.7, r4(sz), 0]]})
    G["granite"].append(f"{key} sanctum cornice")
    top, vn = dv.vimana(add, f"{key} vimana", sx, 8.2, sz, sw + .4, vim["talas"], griva=vim.get("griva"), shikhara=vim["shikhara"], stupi=vim.get("stupi", 1.6),
                        kuta_s=vim.get("kuta_s"), hollow=1, about=f"the GILDED VIMANA over {key}'s sanctum")
    G["gold"] += vn["walls"] + vn["haras"] + vn["crown"]
    # the ardha mandapa before the sanctum (east): roofed on pillars
    m0 = sx + sw / 2
    pts = [[r4(m0 + 1.8 + i * 3.0), .3, r4(sz + s_ * 3.2), 0] for i in range(4) for s_ in (-1, 1)]
    pillars(f"{key} mandapa", pts, 5.5)
    roof(f"{key} mandapa", [(m0 - .2, sz - 4.6, m0 + 11.8, sz + 4.6)], 5.8)
    return top

# Sundareswarar: OSM's block; the inner prakara's east wall carries the three-storey gopuram; its sanctum faces east on the axis
sx0, sz0, sx1, sz1 = SUND
axis = -17.4
TOPS = {k: v[1] for k, v in GOP.items()}
TOPS["sundareswarar vimana"] = shrine("sundareswarar", SUND, (sx0 + 9.5, sz0 + 9.5, 0.3, sz1 - 9.5), (ctr(782520828)[0], axis, 10.0),
                                      [(sx1 - 2, axis - 2.2, sx1 + 2, axis + 2.2), (sx0 - 2, axis - 2.2, sx0 + 12, axis + 2.2),
                                       (-24.5, sz0 - 2, -20.5, sz0 + 12), (-27.5, sz1 - 12, -23.5, sz1 + 2)],
                                      {"talas": [(8.4, 2.4), (6.6, 1.9)], "griva": (4.0, 1.2), "shikhara": "octagon", "stupi": 1.8},
                                      about="the SUNDARESWARAR SHRINE on OSM's 103 x 79 m block: its walls, the inner prakara's wall")
# Meenakshi: west wall is the third prakara's; the three-storey gopuram in its east wall, Kadaka in the west
mx0, mz0, mx1, mz1 = MEEN
maxis = ctr(782520827)[1]
TOPS["meenakshi vimana"] = shrine("meenakshi", MEEN, (mx0 + 9.0, mz0 + 8.0, mx1 - 14.0, mz1 - 8.0), (ctr(782520829)[0], maxis, 9.0),
                                  [(mx1 - 16, maxis - 2.2, mx1 + 2, maxis + 2.2), (mx0 - 2, maxis - 2.2, mx0 + 11, maxis + 2.2),
                                   (-72.0, mz0 - 2, -68.0, mz0 + 10)],
                                  {"talas": [(7.4, 2.2), (5.8, 1.7)], "griva": (3.6, 1.1), "shikhara": "square", "stupi": 1.6}, outer_skip=(0, 3),
                                  about="MEENAKSHI'S SHRINE on OSM's 73 x 53 m block")
# the flagstaff (dhvajastambha) and Nandi before Sundareswarar, in the Kambathadi Mandapam
fx = 20.0
add("dhvajastambha base", {"type": "box", "width": 2.2, "length": 2.2, "height": 1.4, "at": [[fx, .12, axis, 0]]}, about="the gilded flagstaff (dhvajastambha) before Sundareswarar")
add("dhvajastambha", {"type": "column", "radius": .3, "height": 11.0, "sides": 8, "taper": .7, "at": [[fx, 1.52, axis, 0]]})
G["granite"].append("dhvajastambha base"); G["gold"].append("dhvajastambha")
G["granite"] += dv.nandi(add, "nandi", [[r4(fx + 4.5), .12, axis, math.pi]], L=2.6, about="Nandi, facing the shrine")
pts = [[r4(fx - 5 + i * 3.3), .12, r4(axis + sz * dz), 0] for i in range(5) for sz in (-1, 1) for dz in (4.0, 7.5)]
pillars("kambathadi mandapam", pts, 6.0)
roof("kambathadi mandapam", [(fx - 5.8, axis - 8.3, fx + 8.8, axis - 3.2), (fx - 5.8, axis + 3.2, fx + 8.8, axis + 8.3)], 6.12)

# ---- the corridors along the third prakara's wall (inside), where nothing else stands --------------------------------------------
def inside(p, R, m=0.0): return R[0] - m < p[0] < R[2] + m and R[1] - m < p[1] < R[3] + m
CW = 6.0
area2 = sum(INNER[i][0] * INNER[(i + 1) % len(INNER)][1] - INNER[(i + 1) % len(INNER)][0] * INNER[i][1] for i in range(len(INNER)))
busy = [SUND, MEEN, (TANK[0] - CO - .5, TANK[1] - CO - .5, TANK[2] + CO + .5, TANK[3] + CO + .5)] + GR
cpts, croofs = [], {}
for (p, q) in INNER_RUNS:
    L = math.dist(p, q)
    if L < 12: continue
    dx, dz = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    nx_, nz_ = (-dz, dx) if area2 > 0 else (dz, -dx)                 # (inward)
    a, b = .5, L - .5
    ok = [t for t in [a + (b - a) * k / 60 for k in range(61)]
          if not any(inside((p[0] + dx * t + nx_ * u, p[1] + dz * t + nz_ * u), R, 1.0) for R in busy for u in (1.0, CW))]
    if len(ok) < 8: continue
    # (the free stretch(es) along it)
    runs, s = [], ok[0]
    for t0, t1 in zip(ok, ok[1:] + [None]):
        if t1 is None or t1 - t0 > (b - a) / 60 + 1e-6: runs.append((s, t0)); s = t1
    for s0, s1 in runs:
        if s1 - s0 < 8: continue
        n = max(1, int((s1 - s0) // 3.6))
        for i in range(n + 1):
            t = s0 + (s1 - s0) * i / n
            cpts.append([r4(p[0] + dx * t + nx_ * (CW - .6)), .12, r4(p[1] + dz * t + nz_ * (CW - .6)), 0])
        m = (s0 + s1) / 2
        croofs.setdefault((r4(s1 - s0 + .6), r4(CW)), []).append([r4(p[0] + dx * m + nx_ * (CW / 2 + .82)), 6.12, r4(p[1] + dz * m + nz_ * (CW / 2 + .82)), r4(yaw_along(dx, dz))])
pillars("prakara corridor", cpts, 6.0)
for i, ((w, l), ps) in enumerate(sorted(croofs.items())):
    add(f"prakara corridor roof {i + 1}", {"type": "box", "width": w, "length": l, "height": .45, "flatRoof": True, "at": ps},
        about="the long pillared corridors inside the third prakara's wall, their ceilings painted" if i == 0 else None)
    G["roofs"].append(f"prakara corridor roof {i + 1}"); G["ceilings"].append(f"prakara corridor roof {i + 1}")
emit_pillars()
for n in G["roofs"]: D.build.remove(n); D.build.append(n)        # (the roofs after the pillars they rest on)

D.first(PAV)
ABOUT = ("THE MEENAKSHI TEMPLE, Madurai, as the Nayaks rebuilt it (16th-17th century), on OpenStreetMap's plan %s: the outer wall "
         "(267 x 232 m) turned 14 degrees off the compass and its four great GOPURAMS at their mapped places -- the south one the "
         "tallest, %.0f m, the east %.0f, west %.0f, north %.0f, nine storeys each -- the seven-storey Chitra gopuram, the third "
         "prakara's wall and its five-storey gopurams (Swami Sannadhi, Chinna Mottai, the west gate, Kadaka, Nadukkattu), the "
         "three-storey gopurams at the shrines' doors; every gopuram a granite base with its gateway passage, storeys of painted "
         "stucco walls, each with its bhadra and window, the kapota and the hara of kutas and shalas, stucco figures standing in "
         "its gaps, the barrel-vaulted crown, its horseshoe gables and gilded kalashas. SUNDARESWARAR'S and MEENAKSHI'S shrines "
         "as walled blocks round a roofed pillared corridor, their sanctums under GILDED VIMANAS; the GOLDEN LOTUS TANK (50 x 37 m) "
         "stepped down to its water, the gilded lotus, the colonnade round it; the HALL OF A THOUSAND PILLARS (985 pillars, the "
         "Nataraja shrine); the Meenakshi Nayakkar and ASHTA SHAKTI mandapams, the way in from the east; the flagstaff and Nandi; "
         "the long corridors inside the third prakara's wall. (code/tools/archgen/meenakshi.py, code/tools/archgen/dravida.py)"
         % (ATTRIBUTION, TOPS["south gopuram"], TOPS["east gopuram"], TOPS["west gopuram"], TOPS["north gopuram"]))
FACTS = {
    "south gopuram": {"parts": ["south gopuram kalasha spikes"], "top": 52.0, "src": "Wikipedia: 170 ft (51.9 m), the tallest, nine storeys"},
    "east gopuram": {"parts": ["east gopuram kalasha spikes"], "top": 49.0, "src": "published 161 ft"},
    "west gopuram": {"parts": ["west gopuram kalasha spikes"], "top": 47.0, "src": "published 154 ft"},
    "north gopuram": {"parts": ["north gopuram kalasha spikes"], "top": 49.0, "src": "published 160 ft"},
    "gopurams": {"count": 14, "src": "Wikipedia: 14 towers -- four of nine storeys, one of seven, five of five, two of three, and the two gilded vimanas"},
    "outer wall": {"length": 267.0, "width": 232.0, "src": "OSM relation 21232993 (published ~254 x 237 m)"},
    "golden lotus tank": {"parts": ["tank steps 1"], "length": 50.0, "width": 37.0, "src": "Wikipedia: 165 x 120 ft"},
    "thousand pillar hall": {"parts": ["thousand pillar hall pillars"], "count": 985, "src": "Wikipedia: 985 carved pillars; OSM way 782481290 its outline"}}
SIGNATURE = ["south gopuram tala 1", "south gopuram crown", "south gopuram kalashas", FIGS[0][0], "gopuram shalas 0.75", "tank water", "golden lotus petals",
             "thousand pillar hall pillars", "meenakshi vimana shikhara", "sundareswarar vimana shikhara", "ashta shakti vault"]
assert all(n in D.parts for n in SIGNATURE), [n for n in SIGNATURE if n not in D.parts]
D.write(f"assets/architecture/{NAME}.json", "Meenakshi Temple", ABOUT, era="1559-1878", region="India, Tamil Nadu", facts=FACTS, signature=SIGNATURE)

PAINT = ["#c0392b", "#2f6fa8", "#3f9a55", "#e07fa0", "#e3c03c", "#f2eee4"]
ACC = ["#8f2a20", "#1f4f7a", "#2c6e3c", "#b85f7d", "#b8972a", "#cfc8b8"]
rules = [{"parts": FIGS[c], "color": PAINT[c], "accent": ACC[c], "pat": "plaster",
          **({"_about": "the stucco figures, painted red, blue, green, pink, yellow, white"} if c == 0 else {})} for c in range(6)]
rules += [
    {"parts": G["water"], "color": "#3d6f6a", "accent": "#2f5853", "pat": "plaster", "_about": "the tank's water"},
    {"parts": G["dark"], "color": "#1c1814", "accent": "#100d0a", "pat": "plaster", "_about": "the windows of the storeys, the gables' hollows, the sanctum doors: dark"},
    {"parts": G["ceilings"], "surface": "ceiling", "pattern": "painted/madurai ceiling", "palette": "madurai-ceiling", "_about": "the corridors' and halls' ceilings, painted with lotus medallions"},
    {"parts": G["gold"], "pattern": "roofs/gold leaf", "palette": "gold", "_about": "the gilded vimanas, kalashas, lotus and flagstaff"},
    {"parts": G["stucco"], "pattern": "stone/gopuram stucco", "palette": "madurai-stucco", "_about": "the storeys' walls: painted stucco gods in niches between pilasters"},
    {"parts": G["stucco2"], "pattern": "stone/gopuram stucco", "palette": "madurai-stucco-2", "_about": "(alternate storeys in other colours)"},
    {"parts": G["shalas"], "pattern": "stone/plaster", "palette": "madurai-hara", "_about": "the hara's aedicules, painted: the shalas pink"},
    {"parts": G["kutas"], "pattern": "stone/plaster", "palette": "madurai-kuta", "_about": "the corner kutas sky blue"},
    {"parts": G["kuta roofs"] + G["shala roofs"] + G["crowns"], "pattern": "stone/plaster", "palette": "madurai-crown", "_about": "their roofs and the crowns"},
    {"parts": G["gables"], "pattern": "stone/plaster", "palette": "madurai-paint", "_about": "the horseshoe gables"},
    {"parts": G["cornices"], "pattern": "stone/plaster", "palette": "madurai-cornice", "_about": "the kapotas: bands of paint"},
    {"parts": G["pilasters"], "pattern": "stone/ashlar", "palette": "granite", "_about": "the bases' pilasters, the base's granite"},
    {"parts": G["doors"], "color": "#5b3a22", "accent": "#3d2716", "pat": "plaster", "_about": "the gateways' wooden doors, pinned back"},
    {"parts": G["shafts"], "side": "out", "pattern": "stone/deva koshtha", "palette": "madurai-granite", "scale": .45, "_about": "the pillars: figures carved on every shaft, a warm grey-brown granite"},
    {"parts": G["pillars"], "pattern": "stone/ashlar", "palette": "madurai-granite", "_about": "their brackets"},
    {"parts": G["koshtas"], "pattern": "stone/ashlar", "palette": "madurai-granite-dark", "_about": "the gopuram bases' niches: a darker stone behind the gods standing in them"},
    {"parts": G["ashta"], "pattern": "stone/gopuram stucco", "palette": "madurai-stucco", "scale": .6, "_about": "the Ashta Shakti's gable: painted stucco figures"},
    {"parts": G["floors"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite", "_about": "the paving, floors, steps"},
    {"parts": G["roofs"], "pattern": "stone/plaster", "palette": "plaster-white", "_about": "the flat roofs, limewashed"},
    {"parts": ["ashta shakti vault"], "pattern": "stone/plaster", "palette": "plaster-white", "_about": "the Ashta Shakti's barrel vault, whitewashed stucco"},
    {"parts": G["plaster"], "pattern": "stone/plaster", "palette": "madurai-crown", "_about": "the sanctums' walls"},
    {"pattern": "stone/ashlar", "palette": "granite", "_about": "the granite: gopuram bases, walls, pillars, plinths"}]
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Meenakshi Temple", "building": f"architecture/{NAME}",
    "_about": "The Meenakshi Temple (code/tools/archgen/meenakshi.py): the gopurams' storeys a riot of painted stucco -- walls of gods in niches "
              "in alternating colours, the hara's aedicules, figures in six paints; the granite bases, walls and pillars; the gilded vimanas, "
              "kalashas and lotus; the painted ceilings; the tank's water.",
    "stone": {"color": "#9a968c", "accent": "#7c7870", "pat": "ashlar"}, "rules": rules})
tris_est = None
print(NAME, "tops", {k: round(v, 1) for k, v in TOPS.items()}, "figures", sum(len(v) for v in KIT.figs.values()),
      "kutas", sum(len(v) for v in KIT.kutas.values()), "shalas", sum(len(v) for v in KIT.shalas.values()), "parts", len(D.parts),
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
